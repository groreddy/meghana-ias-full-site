const menuButton = document.querySelector(".menu-toggle");
const navigation = document.querySelector("#nav-links");
const tabs = [...document.querySelectorAll('[role="tab"]')];

menuButton.addEventListener("click", () => {
  const expanded = menuButton.getAttribute("aria-expanded") === "true";
  menuButton.setAttribute("aria-expanded", String(!expanded));
  menuButton.setAttribute("aria-label", expanded ? "Open navigation menu" : "Close navigation menu");
  navigation.classList.toggle("is-open", !expanded);
});

navigation.addEventListener("click", (event) => {
  const link = event.target.closest("a");
  if (link) {
    revealExamTarget(link.hash);
    menuButton.setAttribute("aria-expanded", "false");
    menuButton.setAttribute("aria-label", "Open navigation menu");
    navigation.classList.remove("is-open");
    navigation.querySelectorAll("details").forEach((dropdown) => {
      dropdown.open = false;
    });
  }
});

function selectExam(exam) {
  const selectedTab = document.querySelector(exam === "appsc" ? "#tab-appsc" : "#tab-tspsc");
  tabs.forEach((tab) => {
    const selected = tab === selectedTab;
    tab.setAttribute("aria-selected", String(selected));
    tab.tabIndex = selected ? 0 : -1;
    document.querySelector(`#${tab.getAttribute("aria-controls")}`).hidden = !selected;
  });
}

tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    selectExam(tab.id === "tab-appsc" ? "appsc" : "tspsc");
  });
});

tabs[0].parentElement.addEventListener("keydown", (event) => {
  const index = tabs.indexOf(event.target);
  if (index === -1) return;

  let nextIndex;
  switch (event.key) {
    case "ArrowLeft":
      nextIndex = (index - 1 + tabs.length) % tabs.length;
      break;
    case "ArrowRight":
      nextIndex = (index + 1) % tabs.length;
      break;
    case "Home":
      nextIndex = 0;
      break;
    case "End":
      nextIndex = tabs.length - 1;
      break;
    default:
      return;
  }

  event.preventDefault();
  const nextTab = tabs[nextIndex];
  nextTab.click();
  nextTab.focus();
});

function revealExamTarget(hash) {
  const target = document.getElementById(hash.slice(1));
  const panel = target?.closest('[role="tabpanel"]');
  if (!panel) return;

  selectExam(panel.id === "panel-appsc" ? "appsc" : "tspsc");
  return target;
}

function followExamHash() {
  const target = revealExamTarget(window.location.hash);
  if (target) target.scrollIntoView();
}

window.addEventListener("hashchange", followExamHash);
followExamHash();

document.querySelectorAll("[data-select-exam]").forEach((button) => {
  button.addEventListener("click", () => {
    selectExam(button.dataset.selectExam);
    document.querySelector("#exams").scrollIntoView();
  });
});

document.querySelector("#year").textContent = new Date().getFullYear();

const enquiryForm = document.querySelector("#enquiry-form");
const academyWhatsAppNumber = "919848092993";

enquiryForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const formData = new FormData(enquiryForm);
  const message = [
    "Hello Meghana IAS Academy, I’d like to enquire about exam preparation.",
    `Name: ${formData.get("name")}`,
    `Phone: ${formData.get("phone")}`,
    `Exam: ${formData.get("exam")}`,
    `Message: ${formData.get("message") || "Not provided"}`
  ].join("\n");
  window.location.href = `https://wa.me/${academyWhatsAppNumber}?text=${encodeURIComponent(message)}`;
});
enquiryForm.querySelector('button[type="submit"]').disabled = false;

const documentList = document.querySelector("#documents-list");
const documentStatus = document.querySelector("#documents-status");
const documentHeading = document.querySelector("#documents-heading");
const viewAllDocuments = document.querySelector("#documents-all");
const documentHash = "#documents?";
let entries;
let renderedVersion;

function renderDocuments() {
  const hash = window.location.hash;
  const folder = hash.startsWith(documentHash)
    ? new URLSearchParams(hash.slice(documentHash.length)).get("folder") || ""
    : "";
  documentHeading.textContent = folder
    ? folder.split("/").join(" / ")
    : "Study Documents";
  viewAllDocuments.hidden = !folder;
  if (!entries) return;

  const prefix = folder.toLowerCase() + "/";
  const matches = folder
    ? entries.filter(({ name }) => name.toLowerCase().startsWith(prefix))
    : entries;
  const version = JSON.stringify([folder, matches]);
  if (version !== renderedVersion) {
    const rows = matches.map(({ name, url }) => {
      const row = document.createElement("li");
      const link = document.createElement("a");
      link.href = url;
      link.textContent = folder ? name.slice(prefix.length) : name;
      row.append(link);
      return row;
    });
    documentList.replaceChildren(...rows);
    documentList.hidden = matches.length === 0;
    renderedVersion = version;
  }

  const status = matches.length ? "" : "No study documents are available here yet.";
  if (documentStatus.textContent !== status) documentStatus.textContent = status;
}

function followDocumentHash() {
  renderDocuments();
  if (window.location.hash.startsWith(documentHash)) {
    documentHeading.scrollIntoView();
  }
}

window.addEventListener("hashchange", followDocumentHash);
followDocumentHash();

async function refreshDocuments() {
  try {
    const response = await fetch("/api/documents", { cache: "no-store" });
    if (!response.ok) throw new Error("Document list unavailable");
    entries = await response.json();
    renderDocuments();
  } catch {
    const status = "The document library is temporarily unavailable. Checking again shortly.";
    if (documentStatus.textContent !== status) documentStatus.textContent = status;
  } finally {
    window.setTimeout(refreshDocuments, 5000);
  }
}

if (window.location.protocol === "file:") {
  documentStatus.textContent = "Start run-site.bat to use the live document library.";
} else {
  refreshDocuments();
}
