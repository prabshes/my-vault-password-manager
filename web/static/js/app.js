const startupCard = document.querySelector("#startup-card");
const vaultDashboard = document.querySelector("#vault-dashboard");
const statusMessage = document.querySelector("#status-message");
const dashboardMessage = document.querySelector("#dashboard-message");

const createForm = document.querySelector("#create-vault-form");
const unlockForm = document.querySelector("#unlock-vault-form");

const passwordInput = document.querySelector("#unlock-password");
const searchInput = document.querySelector("#entry-search");
const entryList = document.querySelector("#entry-list");
const emptyVaultMessage = document.querySelector("#empty-vault-message");

const addEntryButton = document.querySelector("#add-entry-button");
const addEntryForm = document.querySelector("#add-entry-form");
const cancelAddEntryButton = document.querySelector("#cancel-add-entry-button");

const generatePasswordButton = document.querySelector("#generate-password-button");


let editingEntryId = null;
let loadedEntries = [];

function getServiceIcon(website) {
    const value = (website || "").toLowerCase();

    if (value.includes("github.com")) {
        return "/static/icons/github.svg";
    }

    if (value.includes("google.com")) {
        return "/static/icons/google.svg";
    }

    if (value.includes("facebook.com")) {
        return "/static/icons/facebook.svg";
    }

    if (value.includes("instagram.com")) {
        return "/static/icons/instagram.svg";
    }

    if (value.includes("netflix.com")) {
        return "/static/icons/netflix.svg";
    }

    if (value.includes("spotify.com")) {
        return "/static/icons/spotify.svg";
    }

    if (value.includes("tiktok.com")) {
        return "/static/icons/tiktok.svg";
    }

    if (value.includes("x.com") || value.includes("twitter.com")) {
        return "/static/icons/x.svg";
    }

    return "default";
}


function showDashboardMessage(message) {
    dashboardMessage.hidden = false;
    dashboardMessage.textContent = message;
}


function clearDashboardMessage() {
    dashboardMessage.hidden = true;
    dashboardMessage.textContent = "";
}


function setButtonLoading(button, loadingText) {
    button.dataset.originalText = button.textContent;
    button.textContent = loadingText;
    button.disabled = true;
}


function resetButton(button) {
    button.textContent =
        button.dataset.originalText || button.textContent;

    button.disabled = false;
}

function showAddEntryForm() {
    editingEntryId = null;

    addEntryForm.hidden = false;
    addEntryForm.reset();

    document.querySelector("#entry-title").focus();
}




function hideAddEntryForm() {
    editingEntryId = null;

    addEntryForm.hidden = true;
    addEntryForm.reset();

    clearDashboardMessage();

    addEntryButton.focus();
}


async function generateEntryPassword() {
    const passwordInput = document.querySelector("#entry-password");

    dashboardMessage.hidden = false;
    dashboardMessage.textContent = "Generating password...";

    try {
        const response = await fetch("/api/password/generate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                length: 20,
                include_symbols: true,
            }),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to generate password."
            );
        }

        passwordInput.value = data.password;

        dashboardMessage.hidden = false;
        dashboardMessage.textContent = "Password generated.";
    } catch (error) {
        dashboardMessage.hidden = false;
        dashboardMessage.textContent = error.message;
    }
}

function showEditEntryForm(entry) {
    editingEntryId = entry.id;

    document.querySelector("#entry-title").value = entry.title;
    document.querySelector("#entry-website").value = entry.website;
    document.querySelector("#entry-username").value = entry.username;
    document.querySelector("#entry-notes").value = entry.notes;
    document.querySelector("#entry-favorite").checked = entry.favorite;

    const passwordInput = document.querySelector("#entry-password");

    passwordInput.value = "";
    passwordInput.placeholder = "Leave blank to keep current password";

    addEntryForm.hidden = false;
    document.querySelector("#entry-title").focus();
}

async function createEntry(event) {
    event.preventDefault();

    const title = document.querySelector("#entry-title").value;
    const website = document.querySelector("#entry-website").value;
    const username = document.querySelector("#entry-username").value;
    const password = document.querySelector("#entry-password").value;
    const notes = document.querySelector("#entry-notes").value;
    const favorite = document.querySelector("#entry-favorite").checked;

    const submitButton = addEntryForm.querySelector('button[type="submit"]');

    const isEditing = editingEntryId !== null;

    if (!isEditing && !password) {
        showDashboardMessage("Password is required for new entries.");
        return;
    }

    showDashboardMessage(
        isEditing
            ? "Updating password..."
            : "Saving password..."
    );

    setButtonLoading(
        submitButton,
        isEditing
            ? "Updating..."
            : "Saving..."
    );

    try {
        const url =
            editingEntryId === null
                ? "/api/vault/entries"
                : `/api/vault/entries/${editingEntryId}`;

        const method =
            editingEntryId === null
                ? "POST"
                : "PUT";

        const response = await fetch(url, {
            method,
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                title,
                website,
                username,
                password,
                notes,
                favorite,
            }),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to save password."
            );
        }

        hideAddEntryForm();
        await loadVaultEntries();

        showDashboardMessage(
             isEditing
               ? "Password entry updated successfully."
               : "Password entry saved successfully."
        );

        setTimeout(() => {
            clearDashboardMessage();
        }, 4000);



    } catch (error) {
        showDashboardMessage(error.message);
    } finally {
        resetButton(submitButton);
    }
}


async function createVault(event) {
    event.preventDefault();

    const password = document.querySelector("#create-password").value;
    const confirmPassword = document.querySelector("#confirm-password").value;

    statusMessage.hidden = false;
    statusMessage.textContent = "Creating vault...";

    try {
        const response = await fetch("/api/vault/create", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                password,
                confirm_password: confirmPassword,
            }),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to create vault.");
        }

        createForm.reset();

        showDashboard();
        await loadVaultEntries();
    } catch (error) {
        statusMessage.hidden = false;
        statusMessage.textContent = error.message;
    }
}


function showStartupScreen() {
    startupCard.hidden = false;
    vaultDashboard.hidden = true;
}


function showDashboard() {
    startupCard.hidden = true;
    vaultDashboard.hidden = false;
}


function createEntryCard(entry) {
    const card = document.createElement("article");
    card.className = "entry-card";

    const heading = document.createElement("div");
    heading.className = "entry-card-header";

    const title = document.createElement("h2");
    title.textContent = entry.title || "Untitled";

    const iconPath = getServiceIcon(entry.website);

if (iconPath === "default") {
    const serviceIcon = document.createElement("div");
    serviceIcon.className = "service-icon service-icon-default";
    serviceIcon.innerHTML = '<i data-lucide="globe"></i>';
    card.appendChild(serviceIcon);
} else {
    const serviceIcon = document.createElement("img");
    serviceIcon.className = "service-icon";
    serviceIcon.src = iconPath;
    serviceIcon.alt = "";
    card.appendChild(serviceIcon);
}

    heading.appendChild(title);

    if (entry.favorite) {
        const favorite = document.createElement("span");
        favorite.className = "favorite-badge";
        favorite.textContent = "★ Favorite";
        heading.appendChild(favorite);
    }

    const website = document.createElement("p");
    website.className = "entry-website";
    website.textContent = entry.website || "No website";

    const usernameLabel = document.createElement("span");
    usernameLabel.className = "entry-label";
    usernameLabel.textContent = "Username";

    const username = document.createElement("p");
    username.className = "entry-username";
    username.textContent = entry.username || "No username";

    card.appendChild(heading);
    card.appendChild(website);
    card.appendChild(usernameLabel);
    card.appendChild(username);

    if (entry.notes) {
        const notesLabel = document.createElement("span");
        notesLabel.className = "entry-label";
        notesLabel.textContent = "Notes";

        const notes = document.createElement("p");
        notes.className = "entry-notes";
        notes.textContent = entry.notes;

        card.appendChild(notesLabel);
        card.appendChild(notes);
    }

    const passwordArea = document.createElement("div");
    passwordArea.className = "entry-password-area";

    const copyButton = document.createElement("button");
    copyButton.setAttribute("aria-label", `Copy password for ${entry.title}`);
    copyButton.title = "Copy";
    copyButton.type = "button";
    copyButton.innerHTML = '<i data-lucide="copy"></i>';
    copyButton.className = "icon-button";
    

    copyButton.addEventListener("click", async () => {
        try {
            const response = await fetch(
                `/api/vault/entries/${entry.id}/password`
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Unable to load password.");
            }

            await navigator.clipboard.writeText(data.password);

            setTimeout(async () => {
                try {
                    if (navigator.clipboard && window.isSecureContext) {
                        await navigator.clipboard.writeText("");
                    }
                } catch (error) {
                    // Ignore clipboard-clear errors.
                }
            }, 30000);

            
            showDashboardMessage("Password copied.");

            setTimeout(() => {
              clearDashboardMessage();
            }, 2000);
        } catch (error) {
            dashboardMessage.hidden = false;
            dashboardMessage.textContent = error.message;
        }
    });

    const passwordValue = document.createElement("span");
    passwordValue.className = "entry-password";
    passwordValue.textContent = "••••••••";
    passwordValue.dataset.revealed = "false";

    const revealButton = document.createElement("button");
    revealButton.setAttribute(
        "aria-label", `Reveal password for ${entry.title}`
    );
    revealButton.title = "Reveal";
    revealButton.type = "button";
    revealButton.innerHTML = '<i data-lucide="eye"></i>';
    revealButton.className = "icon-button";

    revealButton.addEventListener("click", async () => {
    if (passwordValue.dataset.revealed === "true") {
        passwordValue.textContent = "••••••••";
        passwordValue.dataset.revealed = "false";

        revealButton.innerHTML =
            '<i data-lucide="eye"></i>';
            
        revealButton.title="Reveal";

        lucide.createIcons();
        return;
    }

    revealButton.disabled = true;

    revealButton.innerHTML =
        '<i data-lucide="loader-circle"></i>';

    lucide.createIcons();

    try {
        const response = await fetch(
            `/api/vault/entries/${entry.id}/password`
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to load password."
            );
        }

        passwordValue.textContent = data.password;
        passwordValue.dataset.revealed = "true";

        revealButton.innerHTML =
            '<i data-lucide="eye-off"></i>';
        revealButton.title="Hide";

        lucide.createIcons();

    } catch (error) {
        dashboardMessage.hidden = false;
        dashboardMessage.textContent = error.message;

        revealButton.innerHTML =
            '<i data-lucide="eye"></i>';
        
        revealButton.title="Reveal";
        lucide.createIcons();

    } finally {
        revealButton.disabled = false;
    }
});

    const editButton = document.createElement("button");
    editButton.setAttribute(
        "aria-label", `Edit password entry for ${entry.title}`
    );
    editButton.title = "Edit";
    editButton.type = "button";
    editButton.innerHTML = '<i data-lucide="square-pen"></i>';
    editButton.className = "icon-button";

    editButton.addEventListener("click", () => {
        showEditEntryForm(entry);
    });

    const deleteButton = document.createElement("button");
    deleteButton.setAttribute(
        "aria-label", `Delete password entry for ${entry.title}`
    );
    deleteButton.title = "Delete";
    deleteButton.type = "button";
    deleteButton.innerHTML = '<i data-lucide="trash-2"></i>';
    deleteButton.className = "icon-button delete-icon-button";

    deleteButton.addEventListener("click", async () => {
        const confirmed = window.confirm(
            `Delete "${entry.title}"? This cannot be undone.`
        );

        if (!confirmed) {
            return;
        }

        dashboardMessage.hidden = false;
        dashboardMessage.textContent = "Deleting password...";

        try {
            const response = await fetch(
                `/api/vault/entries/${entry.id}`,
                {
                    method: "DELETE",
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Unable to delete password."
                );
            }

            await loadVaultEntries();
            showDashboardMessage(
                "Password entry deleted successfully."
               );

            setTimeout(() => {
                clearDashboardMessage();
            }, 4000);
        } catch (error) {
            showDashboardMessage(error.message);
        }
    });





    passwordArea.appendChild(passwordValue);
    passwordArea.appendChild(revealButton);
    passwordArea.appendChild(copyButton);

    card.appendChild(passwordArea);
    card.appendChild(deleteButton);

    card.appendChild(editButton);




    return card;
}


function renderEntries(entries) {
    entryList.replaceChildren();

    if (entries.length === 0) {
        emptyVaultMessage.hidden = false;
        return;
    }

    emptyVaultMessage.hidden = true;

    for (const entry of entries) {
        entryList.appendChild(createEntryCard(entry));
    }
    lucide.createIcons();
}


function filterEntries() {
    const query = searchInput.value.trim().toLowerCase();

    if (!query) {
        renderEntries(loadedEntries);
        return;
    }

    const filteredEntries = loadedEntries.filter((entry) => {
        return (
            entry.title.toLowerCase().includes(query) ||
            entry.website.toLowerCase().includes(query) ||
            entry.username.toLowerCase().includes(query) ||
            entry.notes.toLowerCase().includes(query)
        );
    });

    renderEntries(filteredEntries);
}


async function loadVaultEntries() {
    showDashboardMessage("Loading password entries...");

    try {
        const response = await fetch("/api/vault/entries");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to load password entries."
            );
        }

        loadedEntries = data.entries;

        clearDashboardMessage();

        renderEntries(loadedEntries);

    } catch (error) {
        showDashboardMessage(error.message);
    }
}


async function unlockVault(event) {
    event.preventDefault();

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

        passwordInput.value = "";

        showDashboard();
        await loadVaultEntries();
    } catch (error) {
        statusMessage.textContent = error.message;
        passwordInput.value = "";
        passwordInput.focus();
    }
}


async function loadVaultStatus() {
    showStartupScreen();

    statusMessage.hidden = false;
    statusMessage.textContent = "Checking vault status...";

    try {
        const response = await fetch("/api/vault/status");

        if (!response.ok) {
            throw new Error("Unable to load vault status.");
        }

        const data = await response.json();

        if (data.is_unlocked) {
            showDashboard();
            await loadVaultEntries();
            return;
        }

        statusMessage.hidden = true;

        if (data.vault_exists) {
            unlockForm.hidden = false;
            createForm.hidden = true;
        } else {
            createForm.hidden = false;
            unlockForm.hidden = true;
        }
    } catch (error) {
        statusMessage.hidden = false;
        statusMessage.textContent = error.message;
    }
}


async function lockVault() {
    dashboardMessage.hidden = false;
    dashboardMessage.textContent = "Locking vault...";

    try {
        const response = await fetch("/api/vault/lock", {
            method: "POST",
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to lock vault.");
        }

        loadedEntries = [];
        entryList.replaceChildren();
        searchInput.value = "";

        showStartupScreen();

        statusMessage.hidden = true;
        unlockForm.hidden = false;
        createForm.hidden = true;
    } catch (error) {
        dashboardMessage.hidden = false;
        dashboardMessage.textContent = error.message;
    }
}

createForm.addEventListener("submit", createVault);

unlockForm.addEventListener("submit", unlockVault);
searchInput.addEventListener("input", filterEntries);

addEntryButton.addEventListener("click", showAddEntryForm);
cancelAddEntryButton.addEventListener("click", hideAddEntryForm);
addEntryForm.addEventListener("submit", createEntry);

generatePasswordButton.addEventListener("click", generateEntryPassword);


document
    .querySelector("#lock-vault-button")
    .addEventListener("click", lockVault);

document.addEventListener("DOMContentLoaded", loadVaultStatus);
