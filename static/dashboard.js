document.addEventListener("DOMContentLoaded", function () {

    const ctx = document.getElementById("soilChart").getContext("2d");

    new Chart(ctx, {
        type: "bar",
        data: {
            labels: ["Nitrogen", "Phosphorus", "Potassium"],
            datasets: [{
                data: [soilData.N, soilData.P, soilData.K]
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } }
        }
    });

});