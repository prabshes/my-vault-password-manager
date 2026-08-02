async function loadVaultStatus() {
    const statusMessage = document.querySelector("#status-message");
    const createForm = document.querySelector("#create-vault-form");
    const unlockForm = document.querySelector("#unlock-vault-form");

    unlockForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const passwordInput = document.querySelector("#unlock-password");
        const statusMessage = document.querySelector("#status-message");

        statusMessage.hidden = false;
        statusMessage.textContent = "Unlocking vault...";

        try {
            const response = await fetch("/api/vault/unlock", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    password: passwordInput.value,
                }),
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Unable to unlock vault.");
            }

            statusMessage.textContent = "Vault unlocked successfully.";
            passwordInput.value = "";
            unlockForm.hidden = true;
        } catch (error) {
            statusMessage.textContent = error.message;
            passwordInput.value = "";
            passwordInput.focus();
        }
    });

    try {
        const response = await fetch("/api/vault/status");

        if (!response.ok) {
            throw new Error("Unable to load vault status.");
        }

        const data = await response.json();

        statusMessage.hidden = true;

        if (data.vault_exists) {
            unlockForm.hidden = false;
        } else {
            createForm.hidden = false;
        }
    } catch (error) {
        statusMessage.textContent = error.message;
    }
}

document.addEventListener("DOMContentLoaded", loadVaultStatus);

document
    .querySelector("#create-vault-form")
    .addEventListener("submit", (event) => {
        event.preventDefault();
    });

document
    .querySelector("#unlock-vault-form")
    .addEventListener("submit", (event) => {
        event.preventDefault();
    });


