document.addEventListener("DOMContentLoaded", () => {
    const tariffGrid = document.querySelector(".tariff-grid");
    
    if (!tariffGrid) {
        console.error("Не найден контейнер .tariff-grid");
        return;
    }

    fetch("tariffs/backend/tariffs.json")   // путь от index.html к tariffs.json
        .then(response => {
            if (!response.ok) throw new Error("Не удалось загрузить JSON");
            return response.json();
        })
        .then(tariffs => {
            tariffGrid.innerHTML = "";   // очищаем старые примеры

            tariffs.forEach(tariff => {
                const cardHTML = `
                    <div class="tariff-card">
                        <div class="card-header">${tariff.operator} — ${tariff.name}</div>
                        <div class="card-body">
                            <div class="price">${tariff.price}</div>
                            <ul class="features">
                                <li><i class="fas fa-cloud"></i> Интернет: ${tariff.internet}</li>
                                <li><i class="fas fa-phone"></i> Минуты: ${tariff.minutes}</li>
                            </ul>
                            <a href="#" class="btn">Подробнее →</a>
                        </div>
                    </div>
                `;
                tariffGrid.insertAdjacentHTML("beforeend", cardHTML);
            });

            console.log(`Загружено ${tariffs.length} тарифов`);
        })
        .catch(error => {
            console.error("Ошибка загрузки тарифов:", error);
            tariffGrid.innerHTML = `
                <p style="grid-column: 1 / -1; text-align: center; color: red;">
                    Не удалось загрузить тарифы. Убедитесь, что файл tariffs.json существует.
                </p>`;
        });
});
