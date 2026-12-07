using Microsoft.AspNetCore.Diagnostics;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.ViewFeatures;

namespace CloudStorageSystem;

public sealed class ApplicationErrors(ILogger<ApplicationErrors> logger) : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(HttpContext context, Exception exception, CancellationToken ct)
    {
        var (status, message) = exception switch
        {
            AppException error => (error.Status, error.Message),
            BadHttpRequestException invalid => (invalid.StatusCode, "The request is invalid or exceeds its size limit."),
            InvalidDataException => (400, "The request body is invalid or exceeds its limit."),
            OperationCanceledException when !context.RequestAborted.IsCancellationRequested => (504, "The request timed out."),
            _ => (500, "The application could not complete the request.")
        };
        logger.LogWarning("Request {CorrelationId} failed with {Status} ({ExceptionType})", context.TraceIdentifier, status,
            exception.GetType().Name);
        context.Response.StatusCode = status;
        context.Response.Headers.CacheControl = "no-store";
        context.Response.Headers.XContentTypeOptions = "nosniff";
        context.Response.Headers["Referrer-Policy"] = "no-referrer";
        context.Response.Headers["X-Correlation-ID"] = context.TraceIdentifier;
        context.Response.Headers.ContentSecurityPolicy = "default-src 'self'; frame-ancestors 'none'; base-uri 'none'";
        if (context.Request.Path.StartsWithSegments("/api") || context.Request.Headers.Accept.Any(value => value?.Contains("application/json") == true))
            await Results.Problem(statusCode: status, title: message, extensions: new Dictionary<string, object?>
                { ["traceId"] = context.TraceIdentifier }).ExecuteAsync(context);
        else
        {
            var result = new ViewResult
            {
                ViewName = "~/Views/Shared/Error.cshtml",
                StatusCode = status,
                ViewData = new ViewDataDictionary<string>(new Microsoft.AspNetCore.Mvc.ModelBinding.EmptyModelMetadataProvider(),
                    new Microsoft.AspNetCore.Mvc.ModelBinding.ModelStateDictionary()) { Model = message }
            };
            await result.ExecuteResultAsync(new ActionContext(context, context.GetRouteData(), new Microsoft.AspNetCore.Mvc.Abstractions.ActionDescriptor()));
        }
        return true;
    }
}
