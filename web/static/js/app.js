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

const generatePasswordButton = document.querySelector(
  "#generate-password-button",
);

const entryCountBadge = document.querySelector("#entry-count-badge");

const filterAllButton = document.querySelector("#filter-all");

const filterFavoritesButton = document.querySelector("#filter-favorites");

const allCount = document.querySelector("#all-count");

const favoritesCount = document.querySelector("#favorites-count");

const entryModal = document.querySelector("#entry-modal");

const entryFormTitle = document.querySelector("#entry-form-title");

const closeEntryModalButton = document.querySelector("#close-entry-modal");

const entryPasswordInput = document.querySelector("#entry-password");

const toggleEntryPassword = document.querySelector("#toggle-entry-password");

const entryFormMessage = document.querySelector("#entry-form-message");

const startupThemeButton = document.querySelector("#startup-theme-button");

const dashboardThemeButton = document.querySelector("#dashboard-theme-button");

const changeMasterPasswordButton = document.querySelector(
  "#change-master-password-button",
);

const masterPasswordModal = document.querySelector("#master-password-modal");

const changeMasterPasswordForm = document.querySelector(
  "#change-master-password-form",
);

const closeMasterPasswordModalButton = document.querySelector(
  "#close-master-password-modal",
);

const cancelMasterPasswordChangeButton = document.querySelector(
  "#cancel-master-password-change",
);

const currentMasterPasswordInput = document.querySelector(
  "#current-master-password",
);

const newMasterPasswordInput = document.querySelector("#new-master-password");

const confirmNewMasterPasswordInput = document.querySelector(
  "#confirm-new-master-password",
);

const masterPasswordFormMessage = document.querySelector(
  "#master-password-form-message",
);

const submitMasterPasswordChangeButton = document.querySelector(
  "#submit-master-password-change",
);

let activeFilter = "all";

let csrfToken = null;
let sessionGeneration = 0;
let isAuthenticating = false;
let isLockingVault = false;

const SESSION_CHECK_INTERVAL = 5000;

let sessionDeadlineTimer = null;
let sessionDeadline = null;

let sessionMonitorTimer = null;
let sessionCheckInProgress = false;
let editingEntryId = null;
let loadedEntries = [];
let previousFocusedElement = null;
let isSavingEntry = false;
let isGeneratingPassword = false;
let isChangingMasterPassword = false;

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

  if (value.includes("x.com") || value.includes("twitter.com")) {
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
  button.textContent = button.dataset.originalText || button.textContent;

  button.disabled = false;
}

// Replaces a button icon and refreshes Lucide icons.
function setButtonIcon(button, icon) {
  button.innerHTML = `<i data-lucide="${icon}"></i>`;
  lucide.createIcons();
}

// Displays a message inside the password modal.
function showEntryFormMessage(message, type = "info") {
  entryFormMessage.textContent = message;

  entryFormMessage.classList.toggle("is-error", type === "error");

  entryFormMessage.classList.toggle("is-success", type === "success");

  entryFormMessage.hidden = false;
}

// Clears the modal message.
function clearEntryFormMessage() {
  entryFormMessage.textContent = "";
  entryFormMessage.hidden = true;

  entryFormMessage.classList.remove("is-error", "is-success");
}

function showMasterPasswordModal() {
  if (
    !verifyLocalDeadline() ||
    isChangingMasterPassword ||
    !entryModal.hidden
  ) {
    return;
  }

  changeMasterPasswordForm.reset();
  submitMasterPasswordChangeButton.disabled = false;

  masterPasswordFormMessage.textContent = "";
  masterPasswordFormMessage.hidden = true;

  masterPasswordModal.hidden = false;

  document.body.classList.add("modal-open");

  currentMasterPasswordInput.focus();
}

function hideMasterPasswordModal(restoreFocus = true) {
  const wasOpen = !masterPasswordModal.hidden;

  changeMasterPasswordForm.reset();
  submitMasterPasswordChangeButton.disabled = true;
  submitMasterPasswordChangeButton.textContent = "Change Password";

  closeMasterPasswordModalButton.disabled = false;
  cancelMasterPasswordChangeButton.disabled = false;

  masterPasswordFormMessage.textContent = "";
  masterPasswordFormMessage.hidden = true;

  masterPasswordModal.hidden = true;

  if (entryModal.hidden) {
    document.body.classList.remove("modal-open");
  }

  if (restoreFocus && wasOpen && csrfToken) {
    changeMasterPasswordButton.focus();
  }
}

function requestCloseMasterPasswordModal() {
  if (isChangingMasterPassword) {
    return;
  }

  hideMasterPasswordModal();
}

async function changeMasterPassword(event) {
  event.preventDefault();

  if (
    !verifyLocalDeadline() ||
    isChangingMasterPassword ||
    masterPasswordModal.hidden
  ) {
    return;
  }

  masterPasswordFormMessage.hidden = false;

  if (newMasterPasswordInput.value.length < 12) {
    masterPasswordFormMessage.textContent =
      "New password must contain at least 12 characters.";

    return;
  }

  if (newMasterPasswordInput.value !== confirmNewMasterPasswordInput.value) {
    masterPasswordFormMessage.textContent = "New passwords do not match.";

    return;
  }

  if (currentMasterPasswordInput.value === newMasterPasswordInput.value) {
    masterPasswordFormMessage.textContent =
      "Choose a different master password.";

    return;
  }

  const generation = captureSessionGeneration();

  isChangingMasterPassword = true;

  submitMasterPasswordChangeButton.disabled = true;
  closeMasterPasswordModalButton.disabled = true;
  cancelMasterPasswordChangeButton.disabled = true;

  submitMasterPasswordChangeButton.textContent = "Changing Password...";

  masterPasswordFormMessage.textContent = "Re-encrypting your vault...";

  try {
    const pendingResponse = fetch("/api/vault/change-master-password", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRF-Token": csrfToken,
      },
      body: JSON.stringify({
        current_password: currentMasterPasswordInput.value,
        new_password: newMasterPasswordInput.value,
        confirm_password: confirmNewMasterPasswordInput.value,
      }),
      cache: "no-store",
    });

    changeMasterPasswordForm.reset();

    const response = await pendingResponse;
    const data = await response.json();

    if (!isCurrentSession(generation)) {
      return;
    }

    if (handleLockedResponse(response, data)) {
      return;
    }

    if (!response.ok || !data.success) {
      masterPasswordFormMessage.textContent =
        data.error || "Unable to change master password.";

      return;
    }

    clearVaultSession(
      "Master password changed successfully. " +
        "Unlock using your new master password.",
    );
  } catch (error) {
    if (isCurrentSession(generation)) {
      clearVaultSession(
        "Password change could not be confirmed. " +
          "Please unlock your vault again.",
      );
    }
  } finally {
    if (isCurrentSession(generation)) {
      isChangingMasterPassword = false;

      submitMasterPasswordChangeButton.disabled = false;
      closeMasterPasswordModalButton.disabled = false;
      cancelMasterPasswordChangeButton.disabled = false;

      submitMasterPasswordChangeButton.textContent = "Change Password";
    }
  }
}

// Opens the Add Password modal.
function showAddEntryForm() {
  previousFocusedElement = document.activeElement;
  editingEntryId = null;

  addEntryForm.reset();
  clearEntryFormMessage();
  resetEntryPasswordVisibility();

  entryFormTitle.textContent = "Add New Password";

  document.querySelector("#entry-password").placeholder =
    "Enter or generate password";

  entryModal.hidden = false;
  addEntryForm.hidden = false;

  document.body.classList.add("modal-open");

  document.querySelector("#entry-title").focus();
}

// Closes the Add/Edit form and clears temporary messages.
function hideAddEntryForm() {
  editingEntryId = null;

  addEntryForm.reset();
  clearEntryFormMessage();
  resetEntryPasswordVisibility();
  addEntryForm.hidden = true;
  entryModal.hidden = true;

  document.body.classList.remove("modal-open");

  clearDashboardMessage();

  if (previousFocusedElement && previousFocusedElement.isConnected) {
    previousFocusedElement.focus();
  } else {
    addEntryButton.focus();
  }

  previousFocusedElement = null;
}

// Prevents accidental closing during pending operations.
function requestCloseEntryModal() {
  if (isSavingEntry || isGeneratingPassword) {
    return;
  }

  hideAddEntryForm();
}

// Requests a generated password from the backend.
async function generateEntryPassword() {
  if (!csrfToken || isSavingEntry || isGeneratingPassword) {
    return;
  }

  const generation = captureSessionGeneration();

  isGeneratingPassword = true;
  generatePasswordButton.disabled = true;

  const entryPasswordInput = document.querySelector("#entry-password");

  showEntryFormMessage("Generating password...");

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

    if (!isCurrentSession(generation)) {
      return;
    }

    if (!response.ok) {
      throw new Error(data.error || "Unable to generate password.");
    }

    entryPasswordInput.value = data.password;

    showEntryFormMessage("Password generated successfully.", "success");
  } catch (error) {
    if (isCurrentSession(generation)) {
      showEntryFormMessage(error.message, "error");
    }
  } finally {
    if (isCurrentSession(generation)) {
      isGeneratingPassword = false;
      generatePasswordButton.disabled = false;
    }
  }
}

// Opens the modal with existing entry details.
function showEditEntryForm(entry) {
  previousFocusedElement = document.activeElement;
  editingEntryId = entry.id;

  addEntryForm.reset();
  clearEntryFormMessage();
  resetEntryPasswordVisibility();

  entryFormTitle.textContent = "Edit Password Entry";

  document.querySelector("#entry-title").value = entry.title;

  document.querySelector("#entry-website").value = entry.website;

  document.querySelector("#entry-username").value = entry.username;

  document.querySelector("#entry-notes").value = entry.notes;

  document.querySelector("#entry-favorite").checked = entry.favorite;

  const entryPasswordInput = document.querySelector("#entry-password");

  entryPasswordInput.value = "";

  entryPasswordInput.placeholder = "Leave blank to keep current password";

  entryModal.hidden = false;
  addEntryForm.hidden = false;

  document.body.classList.add("modal-open");

  document.querySelector("#entry-title").focus();
}

// Creates a new entry or updates an existing entry.
async function createEntry(event) {
  event.preventDefault();

  if (!csrfToken || isSavingEntry || isGeneratingPassword) {
    return;
  }

  const generation = captureSessionGeneration();

  const title = document.querySelector("#entry-title").value;

  const website = document.querySelector("#entry-website").value;

  const username = document.querySelector("#entry-username").value;

  const password = document.querySelector("#entry-password").value;

  const notes = document.querySelector("#entry-notes").value;

  const favorite = document.querySelector("#entry-favorite").checked;

  const submitButton = addEntryForm.querySelector('button[type="submit"]');

  const isEditing = editingEntryId !== null;

  if (!isEditing && !password) {
    showEntryFormMessage("Password is required for new entries.", "error");
    return;
  }

  showEntryFormMessage(
    isEditing ? "Updating password..." : "Saving password...",
  );

  isSavingEntry = true;

  setButtonLoading(submitButton, isEditing ? "Updating..." : "Saving...");

  try {
    const url = isEditing
      ? `/api/vault/entries/${editingEntryId}`
      : "/api/vault/entries";

    const method = isEditing ? "PUT" : "POST";

    const response = await fetch(url, {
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
    });

    const data = await response.json();

    if (!isCurrentSession(generation)) {
      return;
    }

    if (!response.ok) {
      if (handleLockedResponse(response, data)) {
        return;
      }

      throw new Error(data.error || "Unable to save password.");
    }

    hideAddEntryForm();

    await loadVaultEntries();

    if (!isCurrentSession(generation)) {
      return;
    }

    showDashboardMessage(
      isEditing
        ? "Password entry updated successfully."
        : "Password entry saved successfully.",
    );

    setTimeout(() => {
      if (isCurrentSession(generation)) {
        clearDashboardMessage();
      }
    }, 4000);
  } catch (error) {
    if (isCurrentSession(generation)) {
      showEntryFormMessage(error.message, "error");
    }
  } finally {
    if (isCurrentSession(generation)) {
      isSavingEntry = false;
      resetButton(submitButton);
    }
  }
}

// Creates a new encrypted vault from the startup form.
async function createVault(event) {
  event.preventDefault();

  if (isAuthenticating || csrfToken) {
    return;
  }

  const generation = captureSessionGeneration();

  isAuthenticating = true;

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

    if (generation !== sessionGeneration) {
      return;
    }

    if (!response.ok) {
      throw new Error(data.error || "Unable to create vault.");
    }

    sessionGeneration++;

    csrfToken = data.csrf_token;

    startSessionMonitor();

    createForm.reset();

    showDashboard();

    await loadVaultEntries();
  } catch (error) {
    if (generation === sessionGeneration) {
      statusMessage.hidden = false;
      statusMessage.textContent = error.message;
    }
  } finally {
    isAuthenticating = false;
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

// Captures the identity of the current authenticated session.
function captureSessionGeneration() {
  return sessionGeneration;
}

// Checks whether an operation still belongs to the active session.
function isCurrentSession(generation) {
  return csrfToken !== null && generation === sessionGeneration;
}

// Clears the local session deadline.
function stopSessionDeadline() {
  if (sessionDeadlineTimer !== null) {
    clearTimeout(sessionDeadlineTimer);
  }

  sessionDeadlineTimer = null;
  sessionDeadline = null;
}

// Sets a local deadline using the server's remaining session time.
function updateSessionDeadline(remainingSeconds) {
  stopSessionDeadline();

  if (!Number.isFinite(remainingSeconds) || remainingSeconds < 0) {
    clearVaultSession("Unable to verify session expiry.");
    return;
  }

  const generation = captureSessionGeneration();

  sessionDeadline = Date.now() + remainingSeconds * 1000;

  sessionDeadlineTimer = setTimeout(() => {
    if (isCurrentSession(generation)) {
      clearVaultSession(
        "Session expired. Enter your master password to unlock My Vault.",
      );
    }
  }, remainingSeconds * 1000);
}

// Checks whether the local session deadline has expired.
function verifyLocalDeadline() {
  if (csrfToken && sessionDeadline !== null && Date.now() >= sessionDeadline) {
    clearVaultSession(
      "Session expired. Enter your master password to unlock My Vault.",
    );

    return false;
  }

  return Boolean(csrfToken);
}

// Checks the current session without extending inactivity.
async function checkSessionStatus() {
  if (!csrfToken || sessionCheckInProgress) {
    return;
  }

  const checkedToken = csrfToken;
  const generation = captureSessionGeneration();
  const requestStarted = performance.now();

  sessionCheckInProgress = true;

  try {
    const response = await fetch("/api/vault/status", {
      cache: "no-store",
      signal: AbortSignal.timeout(5000),
    });

    if (!response.ok) {
      throw new Error("Unable to verify vault session.");
    }

    const data = await response.json();

    if (!isCurrentSession(generation) || csrfToken !== checkedToken) {
      return;
    }

    if (!data.is_unlocked || data.csrf_token !== checkedToken) {
      clearVaultSession(
        "Session expired. Enter your master password to unlock My Vault.",
      );

      return;
    }

    const elapsedSeconds = (performance.now() - requestStarted) / 1000;

    updateSessionDeadline(Math.max(0, data.remaining_seconds - elapsedSeconds));
  } catch (error) {
    if (isCurrentSession(generation)) {
      clearVaultSession(
        "Unable to verify session. Please unlock My Vault again.",
      );
    }
  } finally {
    sessionCheckInProgress = false;
  }
}

// Starts periodic session monitoring.
function startSessionMonitor() {
  stopSessionMonitor();
  stopSessionDeadline();

  checkSessionStatus();

  sessionMonitorTimer = setInterval(checkSessionStatus, SESSION_CHECK_INTERVAL);
}

// Stops periodic session monitoring.
function stopSessionMonitor() {
  if (sessionMonitorTimer !== null) {
    clearInterval(sessionMonitorTimer);

    sessionMonitorTimer = null;
  }
}

// Clears sensitive UI state and returns to the unlock screen.
function clearVaultSession(message = "") {
  sessionGeneration++;

  stopSessionMonitor();
  stopSessionDeadline();

  csrfToken = null;
  isSavingEntry = false;
  isGeneratingPassword = false;

  generatePasswordButton.disabled = false;

  const submitButton = addEntryForm.querySelector('button[type="submit"]');

  resetButton(submitButton);

  loadedEntries = [];
  entryList.replaceChildren();

  searchInput.value = "";
  setEntryFilter("all");

  isChangingMasterPassword = false;

  hideAddEntryForm();
  hideMasterPasswordModal(false);

  showStartupScreen();

  unlockForm.hidden = false;
  createForm.hidden = true;

  statusMessage.textContent = message;
  statusMessage.hidden = !message;

  passwordInput.value = "";
  resetMasterPasswordVisibility();
  passwordInput.focus();
}

// Returns the interface to the unlock screen when the vault/session is locked.
function handleLockedResponse(response, data) {
  if (response.status !== 423) {
    return false;
  }

  let message;

  if (data.error === "The vault session is locked.") {
    message = "Session expired. Enter your master password to unlock My Vault.";
  } else {
    message = data.error || "The vault is locked.";
  }

  clearVaultSession(message);

  return true;
}

// Builds and returns one password entry card.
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

    heading.appendChild(serviceIcon);
  } else {
    const serviceIcon = document.createElement("img");

    serviceIcon.className = "service-icon";

    serviceIcon.src = iconPath;

    serviceIcon.alt = "";

    heading.appendChild(serviceIcon);
  }

  heading.appendChild(title);

  const favoriteButton = document.createElement("button");

  favoriteButton.type = "button";

  favoriteButton.className = entry.favorite
    ? "icon-button favorite-button is-favorite"
    : "icon-button favorite-button";

  favoriteButton.title = entry.favorite
    ? "Remove from Favorites"
    : "Add to Favorites";

  favoriteButton.setAttribute("aria-label", favoriteButton.title);

  favoriteButton.setAttribute("aria-pressed", String(Boolean(entry.favorite)));

  favoriteButton.innerHTML = '<i data-lucide="star"></i>';

  favoriteButton.addEventListener("click", async () => {
    favoriteButton.disabled = true;

    try {
      const response = await fetch(`/api/vault/entries/${entry.id}`, {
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
      });

      const data = await response.json();

      if (!response.ok) {
        if (handleLockedResponse(response, data)) {
          return;
        }

        throw new Error(data.error || "Unable to update favorite.");
      }

      await loadVaultEntries();
    } catch (error) {
      showDashboardMessage(error.message);
    } finally {
      favoriteButton.disabled = false;
    }
  });

  heading.appendChild(favoriteButton);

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

  const credentialsBox = document.createElement("div");

  credentialsBox.className = "entry-credentials";

  const usernameRow = document.createElement("div");

  usernameRow.className = "entry-username-row";

  const copyUsernameButton = document.createElement("button");

  copyUsernameButton.type = "button";
  copyUsernameButton.className = "icon-button";
  copyUsernameButton.title = "Copy username";

  copyUsernameButton.setAttribute(
    "aria-label",
    `Copy username for ${entry.title}`,
  );

  copyUsernameButton.innerHTML = '<i data-lucide="copy"></i>';

  copyUsernameButton.disabled = !entry.username;

  copyUsernameButton.addEventListener("click", async () => {
    if (!csrfToken) {
      return;
    }

    const generation = captureSessionGeneration();

    try {
      await navigator.clipboard.writeText(entry.username);

      if (!isCurrentSession(generation)) {
        return;
      }

      showDashboardMessage("Username copied.");

      setTimeout(() => {
        if (isCurrentSession(generation)) {
          clearDashboardMessage();
        }
      }, 2000);
    } catch (error) {
      if (isCurrentSession(generation)) {
        showDashboardMessage("Unable to copy username.");
      }
    }
  });

  usernameRow.appendChild(username);
  usernameRow.appendChild(copyUsernameButton);

  credentialsBox.appendChild(usernameLabel);
  credentialsBox.appendChild(usernameRow);

  card.appendChild(credentialsBox);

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
    if (!csrfToken) {
      return;
    }

    const generation = captureSessionGeneration();

    try {
      const response = await fetch(`/api/vault/entries/${entry.id}/password`);

      const data = await response.json();

      if (!isCurrentSession(generation)) {
        return;
      }

      if (!response.ok) {
        if (handleLockedResponse(response, data)) {
          return;
        }

        throw new Error(data.error || "Unable to load password.");
      }

      await navigator.clipboard.writeText(data.password);

      if (!isCurrentSession(generation)) {
        return;
      }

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
        if (isCurrentSession(generation)) {
          clearDashboardMessage();
        }
      }, 2000);
    } catch (error) {
      if (isCurrentSession(generation)) {
        showDashboardMessage(error.message);
      }
    }
  });

  const passwordValue = document.createElement("span");

  passwordValue.className = "entry-password";

  passwordValue.textContent = "••••••••";

  passwordValue.dataset.revealed = "false";

  const revealButton = document.createElement("button");

  revealButton.setAttribute("aria-label", `Reveal password for ${entry.title}`);

  revealButton.title = "Reveal";
  revealButton.type = "button";

  revealButton.innerHTML = '<i data-lucide="eye"></i>';

  revealButton.className = "icon-button";

  revealButton.addEventListener("click", async () => {
    if (!csrfToken) {
      return;
    }

    const generation = captureSessionGeneration();

    if (passwordValue.dataset.revealed === "true") {
      passwordValue.textContent = "••••••••";

      passwordValue.dataset.revealed = "false";

      setButtonIcon(revealButton, "eye");

      revealButton.title = "Reveal";

      return;
    }

    revealButton.disabled = true;

    setButtonIcon(revealButton, "loader-circle");

    try {
      const response = await fetch(`/api/vault/entries/${entry.id}/password`);

      const data = await response.json();

      if (!isCurrentSession(generation)) {
        return;
      }

      if (!response.ok) {
        if (handleLockedResponse(response, data)) {
          return;
        }

        throw new Error(data.error || "Unable to load password.");
      }

      passwordValue.textContent = data.password;

      passwordValue.dataset.revealed = "true";

      setButtonIcon(revealButton, "eye-off");

      revealButton.title = "Hide";
    } catch (error) {
      if (isCurrentSession(generation)) {
        showDashboardMessage(error.message);

        setButtonIcon(revealButton, "eye");

        revealButton.title = "Reveal";
      }
    } finally {
      if (isCurrentSession(generation)) {
        revealButton.disabled = false;
      }
    }
  });

  const editButton = document.createElement("button");

  editButton.setAttribute(
    "aria-label",
    `Edit password entry for ${entry.title}`,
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
    "aria-label",
    `Delete password entry for ${entry.title}`,
  );

  deleteButton.title = "Delete";

  deleteButton.type = "button";

  deleteButton.innerHTML = '<i data-lucide="trash-2"></i>';

  deleteButton.className = "icon-button delete-icon-button";

  deleteButton.addEventListener("click", async () => {
    const confirmed = window.confirm(
      `Delete "${entry.title}"? This cannot be undone.`,
    );

    if (!confirmed) {
      return;
    }

    showDashboardMessage("Deleting password...");

    try {
      const response = await fetch(`/api/vault/entries/${entry.id}`, {
        method: "DELETE",
        headers: {
          "X-CSRF-Token": csrfToken,
        },
      });

      const data = await response.json();

      if (!response.ok) {
        if (handleLockedResponse(response, data)) {
          return;
        }
        throw new Error(data.error || "Unable to delete password.");
      }

      await loadVaultEntries();

      showDashboardMessage("Password entry deleted successfully.");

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

  const passwordLabel = document.createElement("span");

  passwordLabel.className = "entry-label entry-password-label";

  passwordLabel.textContent = "Password";

  credentialsBox.appendChild(passwordLabel);
  credentialsBox.appendChild(passwordArea);

  const actionToolbar = document.createElement("div");

  actionToolbar.className = "entry-actions";

  actionToolbar.appendChild(editButton);
  actionToolbar.appendChild(deleteButton);

  card.appendChild(actionToolbar);

  return card;
}

// Updates the dashboard entry counters.
function updateEntryCounts() {
  entryCountBadge.textContent = String(loadedEntries.length);

  allCount.textContent = String(loadedEntries.length);

  favoritesCount.textContent = String(
    loadedEntries.filter((entry) => entry.favorite).length,
  );
}

// Changes the active entry filter.
function setEntryFilter(filter) {
  activeFilter = filter;

  const isAll = filter === "all";

  filterAllButton.classList.toggle("active", isAll);

  filterFavoritesButton.classList.toggle("active", !isAll);

  filterAllButton.setAttribute("aria-pressed", String(isAll));

  filterFavoritesButton.setAttribute("aria-pressed", String(!isAll));

  filterEntries();
}

// Displays the appropriate empty-state message.
function showEmptyState() {
  const title = document.querySelector("#empty-state-title");

  const description = document.querySelector("#empty-state-description");

  const icon = document.querySelector("#empty-state-icon");

  if (loadedEntries.length === 0) {
    title.textContent = "Your vault is empty";

    description.textContent = "Add your first password entry to get started.";

    icon.setAttribute("data-lucide", "key-round");
  } else if (
    activeFilter === "favorites" &&
    !loadedEntries.some((entry) => entry.favorite)
  ) {
    title.textContent = "No favorites yet";

    description.textContent = "Mark an entry as a favorite to see it here.";

    icon.setAttribute("data-lucide", "star");
  } else {
    title.textContent = "No matching entries";

    description.textContent = "Try a different search term.";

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
    entryList.appendChild(createEntryCard(entry));
  }

  lucide.createIcons();
}

// Filters entries by search and favorite status.
function filterEntries() {
  const query = searchInput.value.trim().toLowerCase();

  const filteredEntries = loadedEntries.filter((entry) => {
    if (activeFilter === "favorites" && !entry.favorite) {
      return false;
    }

    if (!query) {
      return true;
    }

    return [entry.title, entry.website, entry.username, entry.notes].some(
      (value) =>
        String(value || "")
          .toLowerCase()
          .includes(query),
    );
  });

  renderEntries(filteredEntries);
}

// Loads all vault entries from the backend.
async function loadVaultEntries() {
  if (!csrfToken) {
    return;
  }

  const generation = captureSessionGeneration();

  showDashboardMessage("Loading password entries...");

  try {
    const response = await fetch("/api/vault/entries");

    const data = await response.json();

    if (!isCurrentSession(generation)) {
      return;
    }

    if (!response.ok) {
      if (handleLockedResponse(response, data)) {
        return;
      }

      throw new Error(data.error || "Unable to load password entries.");
    }

    loadedEntries = data.entries;

    clearDashboardMessage();

    filterEntries();
  } catch (error) {
    if (isCurrentSession(generation)) {
      showDashboardMessage(error.message);
    }
  }
}

// Unlocks the vault using the master password.
async function unlockVault(event) {
  event.preventDefault();

  if (isAuthenticating || csrfToken) {
    return;
  }

  const generation = captureSessionGeneration();

  isAuthenticating = true;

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

    if (generation !== sessionGeneration) {
      return;
    }

    if (!response.ok) {
      throw new Error(data.error || "Unable to unlock vault.");
    }

    sessionGeneration++;

    csrfToken = data.csrf_token;

    startSessionMonitor();

    passwordInput.value = "";
    resetMasterPasswordVisibility();

    showDashboard();

    await loadVaultEntries();
  } catch (error) {
    if (generation === sessionGeneration) {
      statusMessage.textContent = error.message;

      passwordInput.value = "";
      resetMasterPasswordVisibility();

      passwordInput.focus();
    }
  } finally {
    isAuthenticating = false;
  }
}

// Checks whether the vault exists and whether it is unlocked.
async function loadVaultStatus() {
  if (isAuthenticating || csrfToken) {
    return;
  }

  const generation = captureSessionGeneration();

  isAuthenticating = true;

  showStartupScreen();

  statusMessage.hidden = false;
  statusMessage.textContent = "Checking vault status...";

  try {
    const response = await fetch("/api/vault/status", {
      cache: "no-store",
    });

    const data = await response.json();

    if (generation !== sessionGeneration) {
      return;
    }

    if (!response.ok) {
      throw new Error("Unable to load vault status.");
    }

    if (data.is_unlocked) {
      sessionGeneration++;

      csrfToken = data.csrf_token;

      startSessionMonitor();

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
    if (generation === sessionGeneration) {
      statusMessage.hidden = false;
      statusMessage.textContent = error.message;
    }
  } finally {
    isAuthenticating = false;
  }
}

// Locks the vault and returns to the startup screen.
async function lockVault() {
  if (!csrfToken || isLockingVault) {
    return;
  }

  isLockingVault = true;
  isAuthenticating = true;

  const token = csrfToken;

  try {
    // Clear sensitive browser data immediately.
    clearVaultSession("Locking vault...");

    const generation = captureSessionGeneration();

    try {
      const response = await fetch("/api/vault/lock", {
        method: "POST",
        headers: {
          "X-CSRF-Token": token,
        },
        signal: AbortSignal.timeout(5000),
      });

      if (generation !== sessionGeneration) {
        return;
      }

      if (response.ok || response.status === 423) {
        statusMessage.textContent = "";
        statusMessage.hidden = true;
        return;
      }

      statusMessage.hidden = false;
      statusMessage.textContent =
        "Local vault cleared. Server lock could not be confirmed.";
    } catch (error) {
      if (generation === sessionGeneration) {
        statusMessage.hidden = false;
        statusMessage.textContent =
          "Local vault cleared. Server lock could not be confirmed.";
      }
    }
  } finally {
    isLockingVault = false;
    isAuthenticating = false;
  }
}

// Applies the selected color theme.
function applyTheme(theme) {
  const isDark = theme === "dark";

  document.documentElement.dataset.theme = isDark ? "dark" : "light";

  const icon = isDark ? "sun" : "moon";

  const label = isDark ? "Switch to light mode" : "Switch to dark mode";

  [startupThemeButton, dashboardThemeButton].forEach((button) => {
    setButtonIcon(button, icon);
    button.setAttribute("aria-label", label);
    button.title = label;
  });
}

// Switches between light and dark mode.
function toggleTheme() {
  const currentTheme = document.documentElement.dataset.theme;

  const newTheme = currentTheme === "dark" ? "light" : "dark";

  applyTheme(newTheme);

  try {
    localStorage.setItem("my-vault-theme", newTheme);
  } catch {
    // Continue if browser storage is unavailable.
  }
}

// Restores the saved theme preference.
function initializeTheme() {
  let savedTheme = "light";

  try {
    savedTheme = localStorage.getItem("my-vault-theme") || "light";
  } catch {
    // Use light mode if browser storage is unavailable.
  }

  applyTheme(savedTheme);
}

// Connect page controls to their event handlers.
createForm.addEventListener("submit", createVault);

unlockForm.addEventListener("submit", unlockVault);

searchInput.addEventListener("input", filterEntries);

addEntryButton.addEventListener("click", showAddEntryForm);

cancelAddEntryButton.addEventListener("click", requestCloseEntryModal);

addEntryForm.addEventListener("submit", createEntry);

generatePasswordButton.addEventListener("click", generateEntryPassword);

document
  .querySelector("#lock-vault-button")
  .addEventListener("click", lockVault);

// Toggles master password visibility.
const toggleMasterPassword = document.querySelector("#toggle-master-password");

toggleMasterPassword.addEventListener("click", () => {
  const isHidden = passwordInput.type === "password";

  passwordInput.type = isHidden ? "text" : "password";

  setButtonIcon(toggleMasterPassword, isHidden ? "eye-off" : "eye");

  toggleMasterPassword.setAttribute(
    "aria-label",
    isHidden ? "Hide master password" : "Show master password",
  );
});

// Resets master password visibility to hidden.
function resetMasterPasswordVisibility() {
  passwordInput.type = "password";

  setButtonIcon(toggleMasterPassword, "eye");

  toggleMasterPassword.setAttribute("aria-label", "Show master password");
}

filterAllButton.addEventListener("click", () => setEntryFilter("all"));

filterFavoritesButton.addEventListener("click", () =>
  setEntryFilter("favorites"),
);

closeEntryModalButton.addEventListener("click", requestCloseEntryModal);

changeMasterPasswordButton.addEventListener("click", showMasterPasswordModal);

closeMasterPasswordModalButton.addEventListener(
  "click",
  requestCloseMasterPasswordModal,
);

cancelMasterPasswordChangeButton.addEventListener(
  "click",
  requestCloseMasterPasswordModal,
);

changeMasterPasswordForm.addEventListener("submit", changeMasterPassword);

// Toggles entry password visibility.
toggleEntryPassword.addEventListener("click", () => {
  const isHidden = entryPasswordInput.type === "password";

  entryPasswordInput.type = isHidden ? "text" : "password";

  setButtonIcon(toggleEntryPassword, isHidden ? "eye-off" : "eye");

  toggleEntryPassword.setAttribute(
    "aria-label",
    isHidden ? "Hide entry password" : "Show entry password",
  );
});

// Resets entry password visibility.
function resetEntryPasswordVisibility() {
  entryPasswordInput.type = "password";

  setButtonIcon(toggleEntryPassword, "eye");

  toggleEntryPassword.setAttribute("aria-label", "Show entry password");
}

// Handles keyboard navigation inside the password modal.
// Handles keyboard navigation inside the active modal.
document.addEventListener("keydown", (event) => {
  const activeModal = !masterPasswordModal.hidden
    ? masterPasswordModal
    : !entryModal.hidden
      ? entryModal
      : null;

  if (!activeModal) {
    return;
  }

  if (event.key === "Escape") {
    event.preventDefault();

    if (activeModal === masterPasswordModal) {
      requestCloseMasterPasswordModal();
    } else {
      requestCloseEntryModal();
    }

    return;
  }

  if (event.key !== "Tab") {
    return;
  }

  const focusableElements = [
    ...activeModal.querySelectorAll(
      "button, input, textarea, select, a[href], [tabindex]",
    ),
  ].filter(
    (element) =>
      !element.disabled &&
      element.tabIndex >= 0 &&
      element.getClientRects().length > 0,
  );

  if (focusableElements.length === 0) {
    return;
  }

  const firstElement = focusableElements[0];
  const lastElement = focusableElements[focusableElements.length - 1];

  if (event.shiftKey) {
    if (
      document.activeElement === firstElement ||
      !activeModal.contains(document.activeElement)
    ) {
      event.preventDefault();
      lastElement.focus();
    }
  } else if (
    document.activeElement === lastElement ||
    !activeModal.contains(document.activeElement)
  ) {
    event.preventDefault();
    firstElement.focus();
  }
});

startupThemeButton.addEventListener("click", toggleTheme);

dashboardThemeButton.addEventListener("click", toggleTheme);

// Revalidate when returning to the browser tab.
document.addEventListener("visibilitychange", () => {
  if (!document.hidden && verifyLocalDeadline()) {
    checkSessionStatus();
  }
});

// Revalidate when the browser regains focus.
window.addEventListener("focus", () => {
  if (verifyLocalDeadline()) {
    checkSessionStatus();
  }
});

// Clear sensitive information when disconnected.
window.addEventListener("offline", () => {
  if (csrfToken) {
    clearVaultSession("Network disconnected. Please unlock My Vault again.");
  }
});

// Revalidate when restoring a cached browser page.
window.addEventListener("pageshow", (event) => {
  if (event.persisted && verifyLocalDeadline()) {
    checkSessionStatus();
  }
});

document.addEventListener("DOMContentLoaded", () => {
  lucide.createIcons();
  initializeTheme();
  loadVaultStatus();
});
