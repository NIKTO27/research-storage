// Подтверждение опасных действий: элементы и формы с атрибутом data-confirm.
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-confirm]").forEach((element) => {
        const eventName = element.tagName === "FORM" ? "submit" : "click";
        element.addEventListener(eventName, (event) => {
            if (!window.confirm(element.dataset.confirm)) {
                event.preventDefault();
            }
        });
    });

    // Показ имени и размера выбранного файла перед загрузкой.
    document.querySelectorAll("input[type=file]").forEach((input) => {
        input.addEventListener("change", () => {
            const hint = document.getElementById(input.id + "-hint");
            const file = input.files[0];
            if (hint && file) {
                hint.textContent = `${file.name} — ${(file.size / 1024).toFixed(1)} КБ`;
            }
        });
    });
});
