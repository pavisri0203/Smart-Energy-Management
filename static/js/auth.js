
document.addEventListener("DOMContentLoaded", function () {

    // Logout confirmation
    const logoutForm = document.getElementById("logoutForm");

    if (logoutForm) {
        logoutForm.addEventListener("submit", function (event) {
            const confirmed = confirm(
                "Are you sure you want to logout from Polar EMS?"
            );

            if (!confirmed) {
                event.preventDefault();
            }
        });
    }

});
