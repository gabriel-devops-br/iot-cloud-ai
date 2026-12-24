
let sensorChart;

async function updateDashboard() {
    try {
        const response = await fetch("/summary");

        if (!response.ok) {
            throw new Error("Erro ao consultar a API");
        }

        const data = await response.json();

        document.getElementById("temperature").textContent =
            `${Number(data.average_temperature).toFixed(1)} °C`;

        document.getElementById("humidity").textContent =
            `${Number(data.average_humidity).toFixed(1)} %`;

        document.getElementById("total-events").textContent =
            data.total_events;

        document.getElementById("api-status").textContent = "Online";

        updateChart(data);

    } catch (error) {
        console.error("Erro no dashboard:", error);

        document.getElementById("api-status").textContent = "Offline";
    }
}

function updateChart(data) {
    const values = [
        Number(data.average_temperature),
        Number(data.average_humidity)
    ];

    if (sensorChart) {
        sensorChart.data.datasets[0].data = values;
        sensorChart.update();
        return;
    }

    const context = document.getElementById("sensorChart");

    sensorChart = new Chart(context, {
        type: "bar",

        data: {
            labels: ["Temperatura média (°C)", "Umidade média (%)"],

            datasets: [{
                label: "Média dos sensores",
                data: values,
                backgroundColor: [
                    "rgba(251, 146, 60, 0.75)",
                    "rgba(56, 189, 248, 0.75)"
                ],
                borderColor: [
                    "#fb923c",
                    "#38bdf8"
                ],
                borderWidth: 1,
                borderRadius: 8
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    labels: {
                        color: "#cbd5e1"
                    }
                }
            },

            scales: {
                x: {
                    ticks: {
                        color: "#94a3b8"
                    },
                    grid: {
                        display: false
                    }
                },

                y: {
                    beginAtZero: true,
                    ticks: {
                        color: "#94a3b8"
                    },
                    grid: {
                        color: "rgba(148, 163, 184, 0.12)"
                    }
                }
            }
        }
    });
}

// Primeira atualização
updateDashboard();

// Atualiza os indicadores a cada 10 segundos
setInterval(updateDashboard, 10000);
