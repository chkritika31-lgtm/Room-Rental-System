
// Confirm before deleting an item
function confirmDelete() {
    return confirm("Are you sure you want to delete this item?");
}

// Password visibility
function togglePassword(inputId) {
    const field = document.getElementById(inputId);

    if (field) {
        field.type = field.type === "password"
            ? "text"
            : "password";
    }
}

// Compare property selection
function compareProperties() {
    const selected = document.querySelectorAll(
        'input[name="compare"]:checked'
    );

    if (selected.length < 2) {
        alert("Please select at least two properties.");
        return;
    }

    if (selected.length > 3) {
        alert("You can compare up to three properties.");
        return;
    }

    const params = new URLSearchParams();

    selected.forEach(item => {
        params.append("id", item.value);
    });

    window.location.href = "/compare?" + params.toString();
}

// Calculate monthly cost
function calculateMonthlyCost() {
    const rent = Number(document.getElementById("rent")?.value || 0);
    const utilities = Number(
        document.getElementById("utilities")?.value || 0
    );
    const transport = Number(
        document.getElementById("transport")?.value || 0
    );

    const total = rent + utilities + transport;

    const result = document.getElementById("total-cost");

    if (result) {
        result.textContent = "Total Monthly Cost: Rs. " + total;
    }
}
