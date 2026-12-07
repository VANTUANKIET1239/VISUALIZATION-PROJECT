using System.Diagnostics;
using System.Threading.RateLimiting;
using CloudStorageSystem;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Http.Features;
using Microsoft.AspNetCore.Mvc;
using Microsoft.OpenApi;

public partial class Program
{
    public static void Main(string[] args) => BuildApplication(new WebApplicationOptions { Args = args }).Run();

    public static WebApplication BuildApplication(WebApplicationOptions options, Action<WebApplicationBuilder>? configure = null)
    {
        var builder = WebApplication.CreateBuilder(options);
        configure?.Invoke(builder);
        var services = builder.Services;
        services.AddOptions<SupabaseOptions>().BindConfiguration("Supabase").Validate(options => options.IsValid(),
            "Supply both an HTTPS Supabase project origin and an sb_publishable_ key, or leave both blank. Use distinct bucket IDs and a supported JWT mode.").ValidateOnStart();
        services.AddOptions<StorageOptions>().BindConfiguration("Storage")
            .Configure<IConfiguration>((options, configuration) =>
            {
                // Use the configured file types as a replacement for the defaults.
                var extensions = configuration.GetSection("Storage:AllowedExtensions").Get<string[]>() ?? options.AllowedExtensions;
                options.AllowedExtensions = extensions.Distinct(StringComparer.Ordinal).ToArray();
            })
            .Validate(options => options.IsValid(), "Check Storage file size, allowed extensions, and signed URL lifetimes.")
            .ValidateOnStart();
        services.AddOptions<BenchmarkOptions>().BindConfiguration("Benchmark").Validate(options => options.IsValid(),
            "Check the benchmark iteration, concurrency, data and time limits.").ValidateOnStart();
        services.AddOptions<SecurityTestOptions>().BindConfiguration("SecurityTests");

        services.AddProblemDetails();
        services.AddExceptionHandler<ApplicationErrors>();
        services.AddControllersWithViews(options => options.Filters.Add(new AutoValidateAntiforgeryTokenAttribute()));
        services.AddAntiforgery(options =>
        {
            options.Cookie.Name = "__Host-cloudlab-csrf";
            options.Cookie.SecurePolicy = CookieSecurePolicy.Always;
            options.Cookie.SameSite = SameSiteMode.Strict;
        });
        const long requestLimit = 105 * 1024L * 1024;
        services.Configure<FormOptions>(options =>
        {
            options.MultipartBodyLengthLimit = requestLimit;
            options.ValueCountLimit = 256;
            options.MultipartHeadersLengthLimit = 8192;
        });
        builder.WebHost.ConfigureKestrel(server => server.Limits.MaxRequestBodySize = requestLimit);
        services.AddRequestTimeouts(options => options.DefaultPolicy = new() { Timeout = TimeSpan.FromMinutes(3) });
        services.AddRateLimiter(options =>
        {
            options.RejectionStatusCode = 429;
            options.OnRejected = (rejected, _) => new ValueTask(Results.Problem(statusCode: 429, title: "Too many requests. Try again shortly.")
                .ExecuteAsync(rejected.HttpContext));
            options.AddPolicy("sensitive", context => RateLimitPartition.GetFixedWindowLimiter(
                context.Connection.RemoteIpAddress?.ToString() ?? "unknown",
                _ => new FixedWindowRateLimiterOptions { PermitLimit = 25, Window = TimeSpan.FromMinutes(1), QueueLimit = 0 }));
            options.AddPolicy("api", context => RateLimitPartition.GetFixedWindowLimiter(
                context.Connection.RemoteIpAddress?.ToString() ?? "unknown",
                _ => new FixedWindowRateLimiterOptions { PermitLimit = 180, Window = TimeSpan.FromMinutes(1), QueueLimit = 0 }));
        });
        services.AddHttpClient("Supabase", client => client.Timeout = TimeSpan.FromSeconds(30))
            .ConfigurePrimaryHttpMessageHandler(() => new SocketsHttpHandler { AllowAutoRedirect = false, UseCookies = false })
            .RemoveAllLoggers();
        services.AddSingleton<SupabaseClient>();
        services.AddSingleton<SupabaseAuthService>();
        services.AddScoped<SupabaseStorageService>();
        services.AddScoped<IStorageService>(provider => provider.GetRequiredService<SupabaseStorageService>());
        services.AddSingleton<SupabaseTokenVerifier>();
        services.AddSingleton<BrowserSessions>();
        services.AddSingleton<SignedLinks>();
        services.AddScoped<BrowserCookieEvents>();
        services.AddAuthentication(BrowserSessions.Scheme)
            .AddCookie(BrowserSessions.Scheme, options =>
            {
                options.Cookie.Name = "__Host-cloudlab";
                options.Cookie.HttpOnly = true;
                options.Cookie.Path = "/";
                options.Cookie.SecurePolicy = CookieSecurePolicy.Always;
                options.Cookie.SameSite = SameSiteMode.Lax;
                options.LoginPath = "/Account/Login";
                options.AccessDeniedPath = "/Account/Denied";
                options.SlidingExpiration = false;
                options.ExpireTimeSpan = BrowserSessions.Lifetime;
                options.EventsType = typeof(BrowserCookieEvents);
                options.ForwardDefaultSelector = context => context.Request.Path.StartsWithSegments("/api")
                    ? SupabaseBearer.SchemeName : null;
            })
            .AddScheme<AuthenticationSchemeOptions, SupabaseBearer>(SupabaseBearer.SchemeName, _ => { });
        services.AddAuthorizationBuilder()
            .SetDefaultPolicy(new Microsoft.AspNetCore.Authorization.AuthorizationPolicyBuilder(BrowserSessions.Scheme)
                .RequireAuthenticatedUser().RequireClaim(BrowserSessions.ModeClaim, BrowserSessions.Interactive).Build())
            .AddPolicy(BrowserSessions.AdminPolicy, policy => policy.AddAuthenticationSchemes(BrowserSessions.Scheme)
                .RequireAuthenticatedUser().RequireClaim(BrowserSessions.ModeClaim, BrowserSessions.Interactive).RequireRole(BrowserSessions.AdminPolicy))
            .AddPolicy(BrowserSessions.RecoveryPolicy, policy => policy.AddAuthenticationSchemes(BrowserSessions.Scheme)
                .RequireAuthenticatedUser().RequireClaim(BrowserSessions.ModeClaim, BrowserSessions.Recovery))
            .AddPolicy("StorageApi", policy => policy.AddAuthenticationSchemes(SupabaseBearer.SchemeName).RequireAuthenticatedUser());

        services.AddEndpointsApiExplorer();
        services.AddSwaggerGen(options =>
        {
            options.SwaggerDoc("v1", new OpenApiInfo { Title = "CloudLab Storage API", Version = "v1" });
            options.AddSecurityDefinition("Bearer", new OpenApiSecurityScheme
            {
                Type = SecuritySchemeType.Http, Scheme = "bearer", BearerFormat = "JWT",
                Description = "Enter a verified Supabase user access token."
            });
            options.AddSecurityRequirement(document => new OpenApiSecurityRequirement
            {
                [new OpenApiSecuritySchemeReference("Bearer", document)] = []
            });
        });
        services.AddSingleton<ExperimentFiles>();
        services.AddSingleton<ExperimentHistory>();
        services.AddSingleton<ILocalStorageService, LocalStorageService>();
        services.AddSingleton<ExperimentQueue>();
        services.AddHostedService(provider => provider.GetRequiredService<ExperimentQueue>());
        services.AddScoped<BenchmarkService>();
        services.AddScoped<SecurityTestService>();

        var app = builder.Build();
        _ = app.Services.GetRequiredService<ExperimentFiles>();
        app.UseExceptionHandler(new ExceptionHandlerOptions { AllowStatusCode404Response = true });
        app.Use(async (context, next) =>
        {
            var api = context.Request.Path.StartsWithSegments("/api");
            var swaggerUi = context.Request.Path.StartsWithSegments("/swagger");
            context.Response.Headers.CacheControl = "no-store";
            context.Response.Headers.XContentTypeOptions = "nosniff";
            context.Response.Headers["Referrer-Policy"] = "no-referrer";
            context.Response.Headers["X-Frame-Options"] = "SAMEORIGIN";
            context.Response.Headers["X-Correlation-ID"] = context.TraceIdentifier;
            context.Response.Headers.ContentSecurityPolicy = swaggerUi
                ? "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'"
                : "default-src 'self'; script-src 'self' https://cdn.jsdelivr.net; style-src 'self' https://cdn.jsdelivr.net; img-src 'self' data:; frame-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'self'";
            using var scope = app.Logger.BeginScope(new Dictionary<string, object> { ["CorrelationId"] = context.TraceIdentifier });
            var started = Stopwatch.GetTimestamp();
            await next(context);
            if (api || context.Request.Method != "GET")
                app.Logger.LogInformation("Request {Method} {Endpoint} status {Status} duration {ElapsedMs:F1} ms",
                    context.Request.Method, context.GetEndpoint()?.DisplayName, context.Response.StatusCode,
                    Stopwatch.GetElapsedTime(started).TotalMilliseconds);
        });
        if (!app.Environment.IsDevelopment()) app.UseHsts();
        app.UseHttpsRedirection();
        app.Use(async (context, next) =>
        {
            if (!context.Request.IsHttps && (!app.Environment.IsDevelopment() ||
                context.Request.Method != "GET" || context.Request.Path.StartsWithSegments("/api") ||
                context.Request.Path.StartsWithSegments("/share") || context.Request.Headers.Authorization.Count != 0))
            {
                await Results.Problem(statusCode: 400, title: "Use HTTPS to access CloudLab.").ExecuteAsync(context);
                return;
            }
            await next(context);
        });
        app.UseStaticFiles();
        app.UseRouting();
        app.UseRequestTimeouts();
        app.UseRateLimiter();
        app.UseAuthentication();
        app.UseAuthorization();
        app.UseSwagger();
        app.UseSwaggerUI(options => options.SwaggerEndpoint("/swagger/v1/swagger.json", "CloudLab Storage API v1"));
        app.MapControllers();
        app.MapControllerRoute("default", "{controller=Home}/{action=Index}/{id?}");
        return app;
    }
}
