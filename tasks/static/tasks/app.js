(() => {
    const root = document.documentElement;
    const storageKey = "taskboard-theme";
    const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
    let savedTheme;

    try {
        savedTheme = localStorage.getItem(storageKey);
    } catch {
        // The theme still works when browser storage is unavailable.
    }

    function applyTheme() {
        const theme = savedTheme || (systemTheme.matches ? "dark" : "light");
        root.dataset.theme = theme;
        document.getElementById("theme-toggle")?.setAttribute("aria-pressed", theme === "dark");
    }

    applyTheme();
    systemTheme.addEventListener("change", applyTheme);

    document.addEventListener("DOMContentLoaded", () => {
        const themeToggle = document.getElementById("theme-toggle");
        themeToggle.hidden = false;
        applyTheme();

        themeToggle.addEventListener("click", () => {
            savedTheme = root.dataset.theme === "dark" ? "light" : "dark";
            applyTheme();
            try {
                localStorage.setItem(storageKey, savedTheme);
            } catch {
                // Keep the current theme for this page.
            }
        });

        const dialog = document.getElementById("delete-dialog");
        if (typeof dialog?.showModal !== "function") {
            return;
        }

        const deleteForm = document.getElementById("delete-form");
        const title = document.getElementById("delete-task-title");
        for (const link of document.querySelectorAll("[data-delete-title]")) {
            link.addEventListener("click", (event) => {
                if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) {
                    return;
                }
                event.preventDefault();
                title.textContent = link.dataset.deleteTitle;
                deleteForm.action = link.href;
                dialog.showModal();
            });
        }
    });
})();
