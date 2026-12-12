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
const cancelAddEntryButton = document.querySelector(
    "#cancel-add-entry-button"
);

const generatePasswordButton = document.querySelector(
    "#generate-password-button"
);

const entryCountBadge = document.querySelector(
    "#entry-count-badge"
);

const filterAllButton =
    document.querySelector("#filter-all");

const filterFavoritesButton =
    document.querySelector("#filter-favorites");

const allCount =
    document.querySelector("#all-count");

const favoritesCount =
    document.querySelector("#favorites-count");

let activeFilter = "all";

let csrfToken = null;
let editingEntryId = null;
let loadedEntries = [];

// Returns the correct local brand icon for a website.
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

    if (
        value.includes("x.com") ||
        value.includes("twitter.com")
    ) {
        return "/static/icons/x.svg";
    }

    return "default";
}

// Displays a message in the dashboard status area.
function showDashboardMessage(message) {
    dashboardMessage.hidden = false;
    dashboardMessage.textContent = message;
}

// Clears and hides the dashboard status message.
function clearDashboardMessage() {
    dashboardMessage.hidden = true;
    dashboardMessage.textContent = "";
}

// Shows a temporary loading state on a button.
function setButtonLoading(button, loadingText) {
    button.dataset.originalText = button.textContent;
    button.textContent = loadingText;
    button.disabled = true;
}

// Restores a button after a loading state.
function resetButton(button) {
    button.textContent =
        button.dataset.originalText || button.textContent;

    button.disabled = false;
}

// Replaces a button icon and refreshes Lucide icons.
function setButtonIcon(button, icon) {
    button.innerHTML = `<i data-lucide="${icon}"></i>`;
    lucide.createIcons();
}

// Opens and resets the Add Password form.
function showAddEntryForm() {
    editingEntryId = null;

    addEntryForm.hidden = false;
    addEntryForm.reset();

    document.querySelector("#entry-title").focus();
}

// Closes the Add/Edit form and clears temporary messages.
function hideAddEntryForm() {
    editingEntryId = null;

    addEntryForm.hidden = true;
    addEntryForm.reset();

    clearDashboardMessage();

    addEntryButton.focus();
}

// Requests a generated password from the backend.
async function generateEntryPassword() {
    const entryPasswordInput =
        document.querySelector("#entry-password");

    showDashboardMessage("Generating password...");

    try {
        const response = await fetch(
            "/api/password/generate",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    length: 20,
                    include_symbols: true,
                }),
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error ||
                "Unable to generate password."
            );
        }

        entryPasswordInput.value = data.password;

        showDashboardMessage(
            "Password generated."
        );
    } catch (error) {
        showDashboardMessage(error.message);
    }
}

// Fills the form with an existing entry for editing.
function showEditEntryForm(entry) {
    editingEntryId = entry.id;

    document.querySelector("#entry-title").value =
        entry.title;

    document.querySelector("#entry-website").value =
        entry.website;

    document.querySelector("#entry-username").value =
        entry.username;

    document.querySelector("#entry-notes").value =
        entry.notes;

    document.querySelector("#entry-favorite").checked =
        entry.favorite;

    const entryPasswordInput =
        document.querySelector("#entry-password");

    entryPasswordInput.value = "";

    entryPasswordInput.placeholder =
        "Leave blank to keep current password";

    addEntryForm.hidden = false;

    document.querySelector("#entry-title").focus();
}

// Creates a new entry or updates an existing entry.
async function createEntry(event) {
    event.preventDefault();

    const title =
        document.querySelector("#entry-title").value;

    const website =
        document.querySelector("#entry-website").value;

    const username =
        document.querySelector("#entry-username").value;

    const password =
        document.querySelector("#entry-password").value;

    const notes =
        document.querySelector("#entry-notes").value;

    const favorite =
        document.querySelector("#entry-favorite").checked;

    const submitButton =
        addEntryForm.querySelector(
            'button[type="submit"]'
        );

    const isEditing = editingEntryId !== null;

    if (!isEditing && !password) {
        showDashboardMessage(
            "Password is required for new entries."
        );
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
        const url = isEditing
            ? `/api/vault/entries/${editingEntryId}`
            : "/api/vault/entries";

        const method =
            isEditing ? "PUT" : "POST";

        const response = await fetch(
            url,
            {
                method,
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRF-Token": csrfToken,
                },
                body: JSON.stringify({
                    title,
                    website,
                    username,
                    password,
                    notes,
                    favorite,
                }),
            }
        );

        const data = await response.json();

        if (!response.ok) {
            if (handleLockedResponse(response, data)) {
                return;
            }

            throw new Error(
                data.error ||
                "Unable to save password."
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

// Creates a new encrypted vault from the startup form.
async function createVault(event) {
    event.preventDefault();

    const password =
        document.querySelector(
            "#create-password"
        ).value;

    const confirmPassword =
        document.querySelector(
            "#confirm-password"
        ).value;

    statusMessage.hidden = false;
    statusMessage.textContent =
        "Creating vault...";

    try {
        const response = await fetch(
            "/api/vault/create",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    },
                body: JSON.stringify({
                    password,
                    confirm_password:
                        confirmPassword,
                }),
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error ||
                "Unable to create vault."
            );
        }

        csrfToken = data.csrf_token;

        createForm.reset();

        showDashboard();

        await loadVaultEntries();

    } catch (error) {
        statusMessage.hidden = false;
        statusMessage.textContent =
            error.message;
    }
}

// Displays the startup/unlock screen.
function showStartupScreen() {
    startupCard.hidden = false;
    vaultDashboard.hidden = true;
}

// Displays the unlocked vault dashboard.
function showDashboard() {
    startupCard.hidden = true;
    vaultDashboard.hidden = false;
}

// Returns the interface to the unlock screen when the vault/session is locked.
function handleLockedResponse(response, data) {
    if (response.status !== 423) {
        return false;
    }

    csrfToken = null;

    loadedEntries = [];
    entryList.replaceChildren();
    searchInput.value = "";
    setEntryFilter("all");

    hideAddEntryForm();
    showStartupScreen();

    unlockForm.hidden = false;
    createForm.hidden = true;

    statusMessage.hidden = false;

    if (data.error === "The vault session is locked.") {
        statusMessage.textContent =
            "Session expired. Enter your master password to unlock My Vault.";
    } else {
        statusMessage.textContent =
            data.error || "The vault is locked.";
    }

    passwordInput.value = "";
    resetMasterPasswordVisibility();
    passwordInput.focus();

    return true;
}

// Builds and returns one password entry card.
function createEntryCard(entry) {
    const card =
        document.createElement("article");

    card.className = "entry-card";

    const heading =
        document.createElement("div");

    heading.className =
        "entry-card-header";

    const title =
        document.createElement("h2");

    title.textContent =
        entry.title || "Untitled";


    const iconPath =
        getServiceIcon(entry.website);

    if (iconPath === "default") {
        const serviceIcon =
            document.createElement("div");

        serviceIcon.className =
            "service-icon service-icon-default";

        serviceIcon.innerHTML =
            '<i data-lucide="globe"></i>';

        heading.appendChild(serviceIcon);

    } else {
        const serviceIcon =
            document.createElement("img");

        serviceIcon.className =
            "service-icon";

        serviceIcon.src =
            iconPath;

        serviceIcon.alt = "";

        heading.appendChild(serviceIcon);
    }


    heading.appendChild(title);


    const favoriteButton =
        document.createElement("button");

    favoriteButton.type = "button";

    favoriteButton.className = entry.favorite
        ? "icon-button favorite-button is-favorite"
        : "icon-button favorite-button";

    favoriteButton.title = entry.favorite
        ? "Remove from Favorites"
        : "Add to Favorites";

    favoriteButton.setAttribute(
        "aria-label",
        favoriteButton.title
    );

    favoriteButton.setAttribute(
        "aria-pressed",
        String(Boolean(entry.favorite))
    );

    favoriteButton.innerHTML =
        '<i data-lucide="star"></i>';

    favoriteButton.addEventListener(
        "click",
        async () => {
            favoriteButton.disabled = true;

            try {
                const response = await fetch(
                    `/api/vault/entries/${entry.id}`,
                    {
                        method: "PUT",
                        headers: {
                            "Content-Type": "application/json",
                            "X-CSRF-Token": csrfToken,
                        },
                        body: JSON.stringify({
                            title: entry.title,
                            website: entry.website,
                            username: entry.username,
                            password: "",
                            notes: entry.notes,
                            favorite: !entry.favorite,
                        }),
                    }
                );

                const data = await response.json();

                if (!response.ok) {
                    if (handleLockedResponse(response, data)) {
                        return;
                    }

                    throw new Error(
                        data.error ||
                        "Unable to update favorite."
                    );
                }

                await loadVaultEntries();

            } catch (error) {
                showDashboardMessage(error.message);

            } finally {
                favoriteButton.disabled = false;
            }
        }
    );

    heading.appendChild(favoriteButton);


    const website =
        document.createElement("p");

    website.className =
        "entry-website";

    website.textContent =
        entry.website || "No website";


    const usernameLabel =
        document.createElement("span");

    usernameLabel.className =
        "entry-label";

    usernameLabel.textContent =
        "Username";


    const username =
        document.createElement("p");

    username.className =
        "entry-username";

    username.textContent =
        entry.username || "No username";


    card.appendChild(heading);
    card.appendChild(website);

    const credentialsBox =
            document.createElement("div");

        credentialsBox.className =
            "entry-credentials";

        const usernameRow =
        document.createElement("div");

    usernameRow.className = "entry-username-row";

    const copyUsernameButton =
        document.createElement("button");

    copyUsernameButton.type = "button";
    copyUsernameButton.className = "icon-button";
    copyUsernameButton.title = "Copy username";

    copyUsernameButton.setAttribute(
        "aria-label",
        `Copy username for ${entry.title}`
    );

    copyUsernameButton.innerHTML =
        '<i data-lucide="copy"></i>';

    copyUsernameButton.disabled = !entry.username;

    copyUsernameButton.addEventListener(
        "click",
        async () => {
            try {
                await navigator.clipboard.writeText(
                    entry.username
                );

                showDashboardMessage("Username copied.");

                setTimeout(() => {
                    clearDashboardMessage();
                }, 2000);

            } catch (error) {
                showDashboardMessage(
                    "Unable to copy username."
                );
            }
        }
    );

    usernameRow.appendChild(username);
    usernameRow.appendChild(copyUsernameButton);

    credentialsBox.appendChild(usernameLabel);
    credentialsBox.appendChild(usernameRow);

    card.appendChild(credentialsBox);


    if (entry.notes) {
        const notesLabel =
            document.createElement("span");

        notesLabel.className =
            "entry-label";

        notesLabel.textContent =
            "Notes";


        const notes =
            document.createElement("p");

        notes.className =
            "entry-notes";

        notes.textContent =
            entry.notes;


        card.appendChild(notesLabel);
        card.appendChild(notes);
    }


    const passwordArea =
        document.createElement("div");

    passwordArea.className =
        "entry-password-area";


    const copyButton =
        document.createElement("button");

    copyButton.setAttribute(
        "aria-label",
        `Copy password for ${entry.title}`
    );

    copyButton.title = "Copy";
    copyButton.type = "button";

    copyButton.innerHTML =
        '<i data-lucide="copy"></i>';

    copyButton.className =
        "icon-button";


    copyButton.addEventListener(
        "click",
        async () => {
            try {
                const response =
                    await fetch(
                        `/api/vault/entries/${entry.id}/password`
                    );

                const data =
                    await response.json();

                if (!response.ok) {
                    if (handleLockedResponse(response, data)) {
                        return;
                    }
                    throw new Error(
                        data.error ||
                        "Unable to load password."
                    );
                }

                await navigator.clipboard.writeText(
                    data.password
                );

                setTimeout(async () => {
                    try {
                        if (
                            navigator.clipboard &&
                            window.isSecureContext
                        ) {
                            await navigator.clipboard
                                .writeText("");
                        }
                    } catch (error) {
                        // Ignore clipboard-clear errors.
                    }
                }, 30000);

                showDashboardMessage(
                    "Password copied."
                );

                setTimeout(() => {
                    clearDashboardMessage();
                }, 2000);

            } catch (error) {
                showDashboardMessage(
                    error.message
                );
            }
        }
    );


    const passwordValue =
        document.createElement("span");

    passwordValue.className =
        "entry-password";

    passwordValue.textContent =
        "••••••••";

    passwordValue.dataset.revealed =
        "false";


    const revealButton =
        document.createElement("button");

    revealButton.setAttribute(
        "aria-label",
        `Reveal password for ${entry.title}`
    );

    revealButton.title = "Reveal";
    revealButton.type = "button";

    revealButton.innerHTML =
        '<i data-lucide="eye"></i>';

    revealButton.className =
        "icon-button";


    revealButton.addEventListener(
        "click",
        async () => {

            if (
                passwordValue.dataset.revealed ===
                "true"
            ) {
                passwordValue.textContent =
                    "••••••••";

                passwordValue.dataset.revealed =
                    "false";

                setButtonIcon(
                    revealButton,
                    "eye"
                );

                revealButton.title =
                    "Reveal";

                return;
            }


            revealButton.disabled = true;

            setButtonIcon(
                revealButton,
                "loader-circle"
            );


            try {
                const response =
                    await fetch(
                        `/api/vault/entries/${entry.id}/password`
                    );

                const data =
                    await response.json();

                if (!response.ok) {
                    if (handleLockedResponse(response, data)) {
                        return;
                    }

                    throw new Error(
                        data.error ||
                        "Unable to load password."
                    );
                }


                passwordValue.textContent =
                    data.password;

                passwordValue.dataset.revealed =
                    "true";


                setButtonIcon(
                    revealButton,
                    "eye-off"
                );

                revealButton.title =
                    "Hide";


            } catch (error) {
                showDashboardMessage(
                    error.message
                );

                setButtonIcon(
                    revealButton,
                    "eye"
                );

                revealButton.title =
                    "Reveal";

            } finally {
                revealButton.disabled =
                    false;
            }
        }
    );


    const editButton =
        document.createElement("button");

    editButton.setAttribute(
        "aria-label",
        `Edit password entry for ${entry.title}`
    );

    editButton.title = "Edit";
    editButton.type = "button";

    editButton.innerHTML =
        '<i data-lucide="square-pen"></i>';

    editButton.className =
        "icon-button";


    editButton.addEventListener(
        "click",
        () => {
            showEditEntryForm(entry);
        }
    );


    const deleteButton =
        document.createElement("button");

    deleteButton.setAttribute(
        "aria-label",
        `Delete password entry for ${entry.title}`
    );

    deleteButton.title =
        "Delete";

    deleteButton.type =
        "button";

    deleteButton.innerHTML =
        '<i data-lucide="trash-2"></i>';

    deleteButton.className =
        "icon-button delete-icon-button";


    deleteButton.addEventListener(
        "click",
        async () => {

            const confirmed =
                window.confirm(
                    `Delete "${entry.title}"? This cannot be undone.`
                );

            if (!confirmed) {
                return;
            }


            showDashboardMessage(
                "Deleting password..."
            );


            try {
                const response =
                    await fetch(
                        `/api/vault/entries/${entry.id}`,
                        {
                            method: "DELETE",
                            headers: {
                                "X-CSRF-Token": csrfToken,
                            },
                        }
                    );

                const data =
                    await response.json();


                if (!response.ok) {
                    if (handleLockedResponse(response, data)) {
                        return;
                    }
                    throw new Error(
                        data.error ||
                        "Unable to delete password."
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
                showDashboardMessage(
                    error.message
                );
            }
        }
    );


    passwordArea.appendChild(
        passwordValue
    );

    passwordArea.appendChild(
        revealButton
    );

    passwordArea.appendChild(
        copyButton
    );


    const passwordLabel =
        document.createElement("span");

    passwordLabel.className =
        "entry-label entry-password-label";

    passwordLabel.textContent = "Password";

    credentialsBox.appendChild(passwordLabel);
    credentialsBox.appendChild(passwordArea);

    const actionToolbar =
        document.createElement("div");

    actionToolbar.className =
        "entry-actions";

    actionToolbar.appendChild(editButton);
    actionToolbar.appendChild(deleteButton);

    card.appendChild(actionToolbar);


        return card;
    }

// Updates the dashboard entry counters.
function updateEntryCounts() {
    entryCountBadge.textContent =
        String(loadedEntries.length);

    allCount.textContent =
        String(loadedEntries.length);

    favoritesCount.textContent =
        String(
            loadedEntries.filter(
                entry => entry.favorite
            ).length
        );
}

// Changes the active entry filter.
function setEntryFilter(filter) {
    activeFilter = filter;

    const isAll = filter === "all";

    filterAllButton.classList.toggle(
        "active", isAll
    );

    filterFavoritesButton.classList.toggle(
        "active", !isAll
    );

    filterAllButton.setAttribute(
        "aria-pressed", String(isAll)
    );

    filterFavoritesButton.setAttribute(
        "aria-pressed", String(!isAll)
    );

    filterEntries();
}

// Displays the appropriate empty-state message.
function showEmptyState() {
    const title = document.querySelector(
        "#empty-state-title"
    );

    const description = document.querySelector(
        "#empty-state-description"
    );

    const icon = document.querySelector(
        "#empty-state-icon"
    );

    if (loadedEntries.length === 0) {
        title.textContent = "Your vault is empty";

        description.textContent =
            "Add your first password entry to get started.";

        icon.setAttribute("data-lucide", "key-round");

    } else if (
        activeFilter === "favorites" &&
        !loadedEntries.some(entry => entry.favorite)
    ) {
        title.textContent = "No favorites yet";

        description.textContent =
            "Mark an entry as a favorite to see it here.";

        icon.setAttribute("data-lucide", "star");

    } else {
        title.textContent = "No matching entries";

        description.textContent =
            "Try a different search term.";

        icon.setAttribute("data-lucide", "search-x");
    }

    emptyVaultMessage.hidden = false;

    lucide.createIcons();
}

// Renders password entries in the dashboard.
function renderEntries(entries) {
    updateEntryCounts();

    entryList.replaceChildren();

    if (entries.length === 0) {
        showEmptyState();
        return;
    }

    emptyVaultMessage.hidden = true;

    for (const entry of entries) {
        entryList.appendChild(
            createEntryCard(entry)
        );
    }

    lucide.createIcons();
}

// Filters entries by search and favorite status.
function filterEntries() {
    const query = searchInput.value
        .trim()
        .toLowerCase();

    const filteredEntries =
        loadedEntries.filter(entry => {

            if (
                activeFilter === "favorites" &&
                !entry.favorite
            ) {
                return false;
            }

            if (!query) {
                return true;
            }

            return [
                entry.title,
                entry.website,
                entry.username,
                entry.notes
            ].some(value =>
                String(value || "")
                    .toLowerCase()
                    .includes(query)
            );
        });

    renderEntries(filteredEntries);
}

// Loads all vault entries from the backend.
async function loadVaultEntries() {
    showDashboardMessage(
        "Loading password entries..."
    );

    try {
        const response =
            await fetch(
                "/api/vault/entries"
            );

        const data =
            await response.json();

        if (!response.ok) {
            if (handleLockedResponse(response, data)) {
                return;
            }

            throw new Error(
                data.error ||
                "Unable to load password entries."
            );
        }

        loadedEntries =
            data.entries;

        clearDashboardMessage();

        filterEntries();

    } catch (error) {
        showDashboardMessage(
            error.message
        );
    }
}

// Unlocks the vault using the master password.
async function unlockVault(event) {
    event.preventDefault();

    statusMessage.hidden =
        false;

    statusMessage.textContent =
        "Unlocking vault...";

    try {
        const response =
            await fetch(
                "/api/vault/unlock",
                {
                    method: "POST",
                    headers: {
                        "Content-Type":
                            "application/json",
                    },
                    body:
                        JSON.stringify({
                            password:
                                passwordInput.value,
                        }),
                }
            );

        const data =
            await response.json();

        if (!response.ok) {
            throw new Error(
                data.error ||
                "Unable to unlock vault."
            );
        }

        csrfToken = data.csrf_token;

        passwordInput.value = "";
        resetMasterPasswordVisibility();

        showDashboard();

        await loadVaultEntries();

    } catch (error) {
        statusMessage.textContent =
            error.message;

        passwordInput.value = "";

        passwordInput.focus();
    }
}

// Checks whether the vault exists and whether it is unlocked.
async function loadVaultStatus() {
    showStartupScreen();

    statusMessage.hidden =
        false;

    statusMessage.textContent =
        "Checking vault status...";

    try {
        const response =
            await fetch(
                "/api/vault/status"
            );

        if (!response.ok) {
            throw new Error(
                "Unable to load vault status."
            );
        }

        const data =
            await response.json();

        if (data.is_unlocked) {
            csrfToken = data.csrf_token;
            showDashboard();

            await loadVaultEntries();

            return;
        }

        statusMessage.hidden =
            true;

        if (data.vault_exists) {
            unlockForm.hidden =
                false;

            createForm.hidden =
                true;

        } else {
            createForm.hidden =
                false;

            unlockForm.hidden =
                true;
        }

    } catch (error) {
        statusMessage.hidden =
            false;

        statusMessage.textContent =
            error.message;
    }
}

// Locks the vault and returns to the startup screen.
async function lockVault() {
    showDashboardMessage(
        "Locking vault..."
    );

    try {
        const response = await fetch(
            "/api/vault/lock",
            {
                method: "POST",
                headers: {
                    "X-CSRF-Token": csrfToken,
                },
            }
        );

        const data = await response.json();

        if (!response.ok) {
            if (handleLockedResponse(response, data)) {
                return;
            }

            throw new Error(
                data.error ||
                "Unable to lock vault."
            );
        }

        csrfToken = null;

        loadedEntries = [];
        entryList.replaceChildren();
        searchInput.value = "";
        setEntryFilter("all");

        hideAddEntryForm();
        showStartupScreen();

        statusMessage.hidden = true;

        unlockForm.hidden = false;
        createForm.hidden = true;

        passwordInput.value = "";
        resetMasterPasswordVisibility();
        passwordInput.focus();

    } catch (error) {
        showDashboardMessage(error.message);
    }
}

// Connect page controls to their event handlers.
createForm.addEventListener(
    "submit",
    createVault
);

unlockForm.addEventListener(
    "submit",
    unlockVault
);

searchInput.addEventListener(
    "input",
    filterEntries
);

addEntryButton.addEventListener(
    "click",
    showAddEntryForm
);

cancelAddEntryButton.addEventListener(
    "click",
    hideAddEntryForm
);

addEntryForm.addEventListener(
    "submit",
    createEntry
);

generatePasswordButton.addEventListener(
    "click",
    generateEntryPassword
);

document
    .querySelector(
        "#lock-vault-button"
    )
    .addEventListener(
        "click",
        lockVault
    );

// Toggles master password visibility.
const toggleMasterPassword = document.querySelector(
    "#toggle-master-password"
);

toggleMasterPassword.addEventListener("click", () => {
    const isHidden = passwordInput.type === "password";

    passwordInput.type = isHidden ? "text" : "password";

    setButtonIcon(
        toggleMasterPassword,
        isHidden ? "eye-off" : "eye"
    );

    toggleMasterPassword.setAttribute(
        "aria-label",
        isHidden
            ? "Hide master password"
            : "Show master password"
    );
});

// Resets master password visibility to hidden.
function resetMasterPasswordVisibility() {
    passwordInput.type = "password";

    setButtonIcon(
        toggleMasterPassword,
        "eye"
    );

    toggleMasterPassword.setAttribute(
        "aria-label",
        "Show master password"
    );
}

filterAllButton.addEventListener(
    "click",
    () => setEntryFilter("all")
);

filterFavoritesButton.addEventListener(
    "click",
    () => setEntryFilter("favorites")
);

document.addEventListener(
    "DOMContentLoaded",
    () => {
        lucide.createIcons();
        loadVaultStatus();
    }
);