(() => {
    const preferred = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    try {
        const stored = localStorage.getItem("cloudlab-theme");
        document.documentElement.dataset.bsTheme = stored === "light" || stored === "dark" ? stored : preferred;
    } catch {
        document.documentElement.dataset.bsTheme = preferred;
    }
})();
