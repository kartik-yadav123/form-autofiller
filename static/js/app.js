/**
 * Intelligent Form Auto-Filler – app.js
 * Handles file upload, form rendering, editing, and submission.
 */

// ── Form field definitions (mirrors mapper.py) ─────────────────────────
const FORM_FIELDS = [
  { key: "full_name",     label: "Full Name",               wide: false },
  { key: "email",         label: "Email Address",           wide: false },
  { key: "phone",         label: "Phone Number",            wide: false },
  { key: "date_of_birth", label: "Date of Birth",           wide: false },
  { key: "gender",        label: "Gender",                  wide: false },
  { key: "nationality",   label: "Nationality",             wide: false },
  { key: "address",       label: "Street Address",          wide: true  },
  { key: "city",          label: "City",                    wide: false },
  { key: "state",         label: "State / Province",        wide: false },
  { key: "zip_code",      label: "ZIP / Postal Code",       wide: false },
  { key: "country",       label: "Country",                 wide: false },
  { key: "occupation",    label: "Occupation / Job Title",  wide: false },
  { key: "employer",      label: "Employer / Company",      wide: false },
  { key: "education",     label: "Highest Education",       wide: false },
  { key: "linkedin",      label: "LinkedIn URL",            wide: false },
  { key: "website",       label: "Personal Website",        wide: false },
  { key: "skills",        label: "Skills",                  wide: true  },
  { key: "summary",       label: "Professional Summary",    wide: true  },
];

// ── DOM references ─────────────────────────────────────────────────────
const dropZone      = document.getElementById("dropZone");
const fileInput     = document.getElementById("fileInput");
const filePreview   = document.getElementById("filePreview");
const fileIcon      = document.getElementById("fileIcon");
const fileName      = document.getElementById("fileName");
const fileSize      = document.getElementById("fileSize");
const clearFileBtn  = document.getElementById("clearFile");
const btnExtract    = document.getElementById("btnExtract");
const btnLabel      = btnExtract.querySelector(".btn-label");
const spinner       = document.getElementById("spinnerExtract");
const uploadError   = document.getElementById("uploadError");

const sectionUpload = document.getElementById("section-upload");
const sectionForm   = document.getElementById("section-form");
const sectionConfirm= document.getElementById("section-confirm");

const formGrid      = document.getElementById("formGrid");
const extractNote   = document.getElementById("extractionNote");
const btnReset      = document.getElementById("btnReset");
const btnSubmit     = document.getElementById("btnSubmit");

const submittedData = document.getElementById("submittedData");
const btnStartOver  = document.getElementById("btnStartOver");

let selectedFile = null;

// ── File extension → icon ──────────────────────────────────────────────
function fileEmoji(name) {
  const ext = name.split(".").pop().toLowerCase();
  const map = { pdf: "📄", docx: "📝", doc: "📝", png: "🖼️", jpg: "🖼️", jpeg: "🖼️" };
  return map[ext] || "📁";
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

// ── File selection ─────────────────────────────────────────────────────
function selectFile(file) {
  selectedFile = file;
  fileIcon.textContent = fileEmoji(file.name);
  fileName.textContent = file.name;
  fileSize.textContent = formatBytes(file.size);
  dropZone.classList.add("hidden");
  filePreview.classList.remove("hidden");
  btnExtract.disabled = false;
  hideError();
}

function clearFile() {
  selectedFile = null;
  fileInput.value = "";
  filePreview.classList.add("hidden");
  dropZone.classList.remove("hidden");
  btnExtract.disabled = true;
  hideError();
}

function showError(msg) {
  uploadError.textContent = msg;
  uploadError.classList.remove("hidden");
}

function hideError() {
  uploadError.classList.add("hidden");
}

// ── Event: file input change ───────────────────────────────────────────
fileInput.addEventListener("change", () => {
  if (fileInput.files[0]) selectFile(fileInput.files[0]);
});

// ── Drag & drop ────────────────────────────────────────────────────────
dropZone.addEventListener("click", (e) => {
  if (e.target.tagName !== "LABEL") fileInput.click();
});

dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.classList.add("drag-over");
});

dropZone.addEventListener("dragleave", () => dropZone.classList.remove("drag-over"));

dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("drag-over");
  const file = e.dataTransfer.files[0];
  if (file) selectFile(file);
});

// ── Clear file button ──────────────────────────────────────────────────
clearFileBtn.addEventListener("click", clearFile);

// ── Load sample document ───────────────────────────────────────────────
async function loadSample(filename) {
  try {
    const resp = await fetch(`/sample/${filename}`);
    if (!resp.ok) throw new Error("Sample not found");
    const blob = await resp.blob();
    const file = new File([blob], filename, { type: blob.type });
    selectFile(file);
  } catch {
    showError("Could not load sample file. Please upload your own document.");
  }
}

// ── Extract & fill form ────────────────────────────────────────────────
btnExtract.addEventListener("click", async () => {
  if (!selectedFile) return;

  hideError();
  btnExtract.disabled = true;
  btnLabel.textContent = "Processing…";
  spinner.classList.remove("hidden");

  try {
    const form = new FormData();
    form.append("document", selectedFile);

    const resp = await fetch("/upload", { method: "POST", body: form });
    const data = await resp.json();

    if (!resp.ok || data.error) {
      showError(data.error || "An unexpected error occurred.");
      return;
    }

    renderForm(data.field_values, data.extracted_text);
    showSection(sectionForm);

  } catch (err) {
    showError("Network error. Please check your connection and try again.");
  } finally {
    btnExtract.disabled = false;
    btnLabel.textContent = "Extract & Fill Form";
    spinner.classList.add("hidden");
  }
});

// ── Render form ────────────────────────────────────────────────────────
function renderForm(values, previewText) {
  // Extraction note
  const filledCount = FORM_FIELDS.filter((f) => values[f.key]?.trim()).length;
  extractNote.innerHTML =
    `✨ Extracted text from your document and auto-filled <strong>${filledCount}` +
    ` of ${FORM_FIELDS.length}</strong> fields. Review and edit as needed.`;

  // Build fields
  formGrid.innerHTML = "";
  FORM_FIELDS.forEach((field) => {
    const value = values[field.key] || "";
    const isFilled = value.trim().length > 0;
    const isTextarea = field.key === "summary" || field.key === "skills" || field.key === "address";

    const wrapper = document.createElement("div");
    wrapper.className = `form-field${field.wide ? " full-width" : ""}${isFilled ? " field-filled" : ""}`;

    const label = document.createElement("label");
    label.className = "field-label";
    label.textContent = field.label;
    label.setAttribute("for", `field-${field.key}`);

    let input;
    if (isTextarea) {
      input = document.createElement("textarea");
      input.rows = field.key === "summary" ? 4 : 2;
    } else {
      input = document.createElement("input");
      input.type = "text";
    }

    input.id = `field-${field.key}`;
    input.name = field.key;
    input.className = `field-input${isFilled ? " auto-filled" : ""}`;
    input.value = value;
    input.placeholder = `Enter ${field.label.toLowerCase()}…`;

    // Remove auto-filled style once user starts editing
    input.addEventListener("input", () => {
      input.classList.remove("auto-filled");
      wrapper.classList.remove("field-filled");
    });

    wrapper.appendChild(label);
    wrapper.appendChild(input);
    formGrid.appendChild(wrapper);
  });
}

// ── Submit form ────────────────────────────────────────────────────────
btnSubmit.addEventListener("click", async () => {
  // Gather values
  const payload = {};
  FORM_FIELDS.forEach((field) => {
    const el = document.getElementById(`field-${field.key}`);
    if (el) payload[field.key] = el.value.trim();
  });

  try {
    const resp = await fetch("/submit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();

    if (!resp.ok || data.error) {
      alert(data.error || "Submission failed.");
      return;
    }

    renderConfirmation(data.submitted_data);
    showSection(sectionConfirm);

  } catch {
    alert("Network error. Please try again.");
  }
});

// ── Render confirmation ────────────────────────────────────────────────
function renderConfirmation(data) {
  submittedData.innerHTML = "";
  FORM_FIELDS.forEach((field) => {
    const value = data[field.key] || "";
    const isWide = field.wide || ["summary", "skills", "address"].includes(field.key);

    const item = document.createElement("div");
    item.className = `data-item${isWide ? " full-width" : ""}`;

    const labelEl = document.createElement("div");
    labelEl.className = "data-label";
    labelEl.textContent = field.label;

    const valueEl = document.createElement("div");
    valueEl.className = value ? "data-value" : "data-value empty";
    valueEl.textContent = value || "—";

    item.appendChild(labelEl);
    item.appendChild(valueEl);
    submittedData.appendChild(item);
  });
}

// ── Navigation helpers ─────────────────────────────────────────────────
function showSection(target) {
  [sectionUpload, sectionForm, sectionConfirm].forEach((s) => {
    s.classList.toggle("hidden", s !== target);
  });
  window.scrollTo({ top: 0, behavior: "smooth" });
}

btnReset.addEventListener("click", () => {
  clearFile();
  showSection(sectionUpload);
});

btnStartOver.addEventListener("click", () => {
  clearFile();
  showSection(sectionUpload);
});