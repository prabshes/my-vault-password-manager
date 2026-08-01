async function loadVaultStatus() {
    const statusMessage = document.querySelector("#status-message");
    const createForm = document.querySelector("#create-vault-form");
    const unlockForm = document.querySelector("#unlock-vault-form");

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