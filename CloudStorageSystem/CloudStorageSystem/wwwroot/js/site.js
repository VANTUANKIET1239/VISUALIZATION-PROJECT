(() => {
    "use strict";

    const $ = (selector, root = document) => root.querySelector(selector);
    const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
    const charts = [];
    const formatBytes = (bytes) => bytes >= 1048576 ? (bytes / 1048576).toFixed(2) + " MiB" :
        bytes >= 1024 ? (bytes / 1024).toFixed(1) + " KiB" : bytes + " B";

    const renderCharts = () => {
        if (!window.Chart) {
            $$("[data-chart]").forEach(canvas => {
                const fallback = document.createElement("p");
                fallback.textContent = "Charts are unavailable. See the recorded values in this page’s tables.";
                canvas.replaceWith(fallback);
            });
            return;
        }
        charts.splice(0).forEach(chart => chart.destroy());
        const theme = getComputedStyle(document.documentElement);
        const palette = ["#48ac89", "#7184ee", "#f2a268", "#db7a9a", "#55a9cd", "#a38ade"];
        const ink = theme.getPropertyValue("--muted").trim();
        const grid = theme.getPropertyValue("--line").trim();
        $$("[data-chart]").forEach(canvas => {
            const specification = JSON.parse(canvas.dataset.chart);
            const doughnut = specification.type === "doughnut";
            const datasets = doughnut ? [{
                data: specification.values, backgroundColor: palette, borderWidth: 0, hoverOffset: 4
            }] : specification.series.map((series, index) => ({
                label: series.label, data: series.values, backgroundColor: palette[index % palette.length], borderRadius: 4
            }));
            charts.push(new Chart(canvas, {
                type: doughnut ? "doughnut" : "bar",
                data: { labels: specification.labels, datasets },
                options: {
                    responsive: true, maintainAspectRatio: false, animation: false,
                    color: ink, cutout: doughnut ? "70%" : undefined,
                    plugins: { legend: { position: doughnut ? "right" : "bottom", labels: { color: ink, usePointStyle: true } } },
                    scales: doughnut ? {} : {
                        x: { ticks: { color: ink }, grid: { display: false } },
                        y: { ticks: { color: ink }, grid: { color: grid }, beginAtZero: true,
                            title: { display: !!specification.unit, text: specification.unit, color: ink } }
                    }
                }
            }));
        });
    };
    renderCharts();

    $("[data-theme]")?.addEventListener("click", () => {
        const root = document.documentElement;
        root.dataset.bsTheme = root.dataset.bsTheme === "dark" ? "light" : "dark";
        try { localStorage.setItem("cloudlab-theme", root.dataset.bsTheme); } catch { /* Theme works for this page. */ }
        renderCharts();
    });
    $("[data-menu]")?.addEventListener("click", (event) => {
        const open = $(".shell").classList.toggle("nav-open");
        event.currentTarget.setAttribute("aria-expanded", String(open));
    });

    const verify = $("[data-email-verify]");
    if (verify) {
        const hash = new URL(window.location.href).searchParams.get("token_hash");
        verify.elements.token_hash.value = hash ?? "";
        window.history.replaceState(null, "", window.location.pathname);
    }

    const deletion = $("[data-delete]");
    if (deletion) {
        const selectAll = $("[data-select-all]", deletion);
        const rows = $$("input[name=keys]", deletion);
        selectAll?.addEventListener("change", () => rows.forEach(row => { row.checked = selectAll.checked; }));
        deletion.addEventListener("submit", event => {
            const single = event.submitter?.hasAttribute("data-single-delete");
            const count = single ? 1 : rows.filter(row => row.checked).length;
            if (count === 0 || !window.confirm("Delete " + count + (count === 1 ? " selected object?" : " selected objects?"))) {
                event.preventDefault();
                if (count === 0) window.alert("Select at least one object.");
                return;
            }
        });
    }

    const sign = $("[data-sign]");
    if (sign) {
        const modal = $("#sign-modal");
        const result = $("[data-sign-result]", modal);
        const message = $("[data-sign-message]", modal);
        const value = $("#share-url", modal);
        const openLink = $("[data-open]", modal);
        let timer;
        let pending;
        const clear = () => {
            clearInterval(timer);
            pending?.abort();
            pending = null;
            result.hidden = true;
            message.textContent = "";
            value.value = "";
            openLink.removeAttribute("href");
        };
        $$("[data-sign-key]").forEach(button => button.addEventListener("click", () => {
            clear();
            sign.elements.key.value = button.dataset.signKey;
            $("#sign-file").textContent = button.dataset.signFile;
            modal.showModal();
        }));
        $("[data-close]", modal).addEventListener("click", () => modal.close());
        modal.addEventListener("close", clear);
        sign.addEventListener("submit", async event => {
            event.preventDefault();
            clear();
            const request = new AbortController();
            pending = request;
            message.textContent = "Creating link…";
            try {
                const response = await fetch(sign.action, {
                    method: "POST", body: new FormData(sign), headers: { Accept: "application/json" }, signal: request.signal
                });
                if (!response.ok || response.redirected) throw new Error("The link could not be created. Check your session.");
                const link = await response.json();
                const uri = new URL(link.url);
                if (uri.protocol !== "https:") throw new Error("The link did not use HTTPS.");
                value.value = uri.href;
                openLink.href = uri.href;
                result.hidden = false;
                const expires = new Date(link.expiresAt);
                const tick = () => {
                    const seconds = Math.max(0, Math.ceil((expires.getTime() - Date.now()) / 1000));
                    message.textContent = seconds ? "Expires at " + expires.toLocaleTimeString() + " · " + seconds + " s remaining" : "Link expired.";
                    if (!seconds) {
                        clearInterval(timer);
                        result.hidden = true;
                        value.value = "";
                        openLink.removeAttribute("href");
                    }
                };
                timer = window.setInterval(tick, 1000);
                tick();
            } catch (error) {
                if (error.name !== "AbortError") message.textContent = "The link could not be created. Check your session and try again.";
            }
        });
        $("[data-copy]", modal).addEventListener("click", async () => {
            try { await navigator.clipboard.writeText(value.value); }
            catch { value.focus(); value.select(); }
        });
    }

    const upload = $("[data-upload]");
    if (upload) {
        const files = $("#files", upload);
        const zone = $("[data-drop]", upload);
        const fileNames = $("[data-file-names]", upload);
        const submit = $("button[type=submit]", upload);
        const meter = $("[data-upload-progress]", upload);
        const status = $("[data-upload-status]", upload);
        const results = $("[data-upload-results]");
        const list = $("[data-result-list]", results);
        const change = () => { fileNames.textContent = [...files.files].map(file => file.name).join(", "); };
        files.addEventListener("change", change);
        zone.addEventListener("dragover", event => { event.preventDefault(); zone.classList.add("dragging"); });
        zone.addEventListener("dragleave", () => zone.classList.remove("dragging"));
        zone.addEventListener("drop", event => {
            event.preventDefault();
            zone.classList.remove("dragging");
            if (event.dataTransfer.files.length) { files.files = event.dataTransfer.files; change(); }
        });
        upload.addEventListener("submit", event => {
            event.preventDefault();
            if (files.files.length > 10) { status.textContent = "Select no more than 10 files."; return; }
            const body = new FormData(upload);
            const request = new XMLHttpRequest();
            request.open("POST", upload.action);
            request.setRequestHeader("Accept", "application/json");
            request.responseType = "json";
            request.timeout = 180000;
            submit.disabled = true;
            meter.value = 0;
            meter.hidden = false;
            status.textContent = "Sending files to the application…";
            request.upload.onprogress = event => {
                if (event.lengthComputable) meter.value = Math.round(event.loaded / event.total * 100);
            };
            request.upload.onload = () => { status.textContent = "Validating and saving files to Supabase…"; };
            request.onload = () => {
                if (request.status < 200 || request.status >= 300 || !Array.isArray(request.response)) {
                    status.textContent = request.response?.title ?? "Upload could not complete. Check your session and file limits.";
                    return;
                }
                list.replaceChildren();
                for (const outcome of request.response) {
                    const row = document.createElement("article");
                    row.className = "upload-result";
                    const title = document.createElement("strong");
                    title.textContent = outcome.filename;
                    const details = document.createElement("span");
                    row.append(title, details);
                    if (outcome.object) {
                        const file = outcome.object;
                        details.textContent = ["Uploaded", file.bucket.name, file.bucket.public ? "Public" : "Private",
                            file.contentType, formatBytes(file.size), new Date(file.createdAt).toLocaleString()].join(" · ");
                        const key = document.createElement("code");
                        key.className = "word-break";
                        key.textContent = file.key;
                        row.append(key);
                    } else {
                        details.className = "text-danger";
                        details.textContent = outcome.error;
                    }
                    list.append(row);
                }
                results.hidden = false;
                status.textContent = request.response.filter(item => item.object).length + " file(s) uploaded.";
                files.value = "";
                change();
            };
            request.onerror = request.ontimeout = () => { status.textContent = "The upload connection was interrupted."; };
            request.onloadend = () => { submit.disabled = false; meter.hidden = true; };
            request.send(body);
        });
    }

    const benchmark = $("[data-benchmark]");
    if (benchmark) {
        const custom = $("[data-custom-size]", benchmark);
        const concurrency = $("#Concurrency", benchmark);
        const button = $("button[type=submit]", benchmark);
        const checked = name => $("input[type=checkbox][name=" + name + "]", benchmark).checked;
        const update = () => {
            const sizes = $$("input[type=checkbox][name=SizesKiB]:checked", benchmark).map(item => Number(item.value));
            if (custom.value && !sizes.includes(Number(custom.value))) sizes.push(Number(custom.value));
            const download = checked("Download");
            const concurrent = $("#Concurrent", benchmark).value === "true";
            const iterations = Number($("#Iterations", benchmark).value);
            $("[data-concurrency-wrap]", benchmark).hidden = !concurrent;
            concurrency.disabled = !concurrent;
            $("input[type=checkbox][name=Integrity]", benchmark).disabled = !download;
            const upload = sizes.reduce((sum, size) => sum + size * 1024, 0) * (iterations + Number(checked("WarmUp")));
            const read = download ? upload : 0;
            const peak = Math.max(0, ...sizes) * 1024 * Math.min(iterations, concurrent ? Number(concurrency.value) : 1);
            const volumes = { upload, download: read, peak, local: checked("Local") ? peak : 0 };
            for (const [kind, bytes] of Object.entries(volumes)) $("[data-volume=" + kind + "]", benchmark).textContent = formatBytes(bytes);
            const exceeds = upload + read > Number(benchmark.dataset.transferMib) * 1048576 ||
                peak > Number(benchmark.dataset.peakMib) * 1048576;
            const message = sizes.length === 0 ? "Choose at least one file size." :
                !download && !checked("Upload") ? "Choose at least one transfer operation." :
                exceeds ? "Reduce the workload to fit the cloud transfer and temporary storage limits." : "";
            $("[data-benchmark-warning]", benchmark).textContent = message;
            button.disabled = !!message;
            return sizes;
        };
        benchmark.addEventListener("input", update);
        benchmark.addEventListener("formdata", event => {
            if (custom.value && !event.formData.getAll("SizesKiB").includes(custom.value))
                event.formData.append("SizesKiB", custom.value);
        });
        update();
    }

    const job = $("[data-job-url]");
    if (job && job.dataset.jobFinished === "false") {
        let misses = 0;
        const poll = async () => {
            try {
                const response = await fetch(job.dataset.jobUrl, { headers: { Accept: "application/json" }, cache: "no-store" });
                if (!response.ok || response.redirected) throw new Error("Progress unavailable.");
                const report = await response.json();
                misses = 0;
                $("[data-job-status]", job).textContent = report.status;
                $("[data-job-count]", job).textContent = report.completed + " of " + report.total;
                $("[data-job-meter]", job).value = report.completed;
                $("[data-job-error]", job).textContent = report.error ?? "";
                if (report.finished) { window.location.reload(); return; }
            } catch {
                if (++misses >= 3) $("[data-job-error]", job).textContent = "Progress is temporarily unavailable. The runner may still be active.";
            }
            window.setTimeout(poll, 1600);
        };
        window.setTimeout(poll, 900);
    }
})();
