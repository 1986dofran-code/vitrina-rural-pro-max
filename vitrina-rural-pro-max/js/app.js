import { catalog } from "../data/catalog.js";

const cardsGrid = document.getElementById("cardsGrid");
const searchInput = document.getElementById("searchInput");
const categoryFilter = document.getElementById("categoryFilter");
const chipContainer = document.getElementById("chipContainer");
const emptyState = document.getElementById("emptyState");
const detailModal = document.getElementById("detailModal");
const modalContent = document.getElementById("modalContent");
const closeModal = document.getElementById("closeModal");
const navToggle = document.getElementById("navToggle");
const mainNav = document.getElementById("mainNav");
const contactForm = document.getElementById("contactForm");
const formSuccess = document.getElementById("formSuccess");

const statProducts = document.getElementById("statProducts");
const statCategories = document.getElementById("statCategories");

const categoryLabels = {
  all: "Todo el menú",
  calientes: "Calientes",
  filtrados: "Filtrados",
  frias: "Frías",
  reposteria: "Repostería",
  postres: "Postres",
  desayunos: "Desayunos"
};

const formFields = ["name", "email", "phone", "guests", "service", "message"];

let activeCategory = "all";
let searchTerm = "";

function init() {
  populateStats();
  renderFilters();
  renderCards(catalog);
  setupEvents();
  animateCounters();
}

function populateStats() {
  const categories = new Set(catalog.map((item) => item.category));
  statProducts.textContent = String(catalog.length);
  statCategories.textContent = String(categories.size);
}

function renderFilters() {
  const categories = ["all", ...new Set(catalog.map((item) => item.category))];

  categoryFilter.innerHTML = categories
    .map((category) => `<option value="${category}">${getCategoryLabel(category)}</option>`)
    .join("");

  chipContainer.innerHTML = categories
    .map((category) => {
      const label = getCategoryLabel(category);
      const activeClass = category === "all" ? "active" : "";
      return `<button type="button" class="chip ${activeClass}" data-category="${category}">${label}</button>`;
    })
    .join("");
}

function renderCards(items) {
  if (!items.length) {
    cardsGrid.innerHTML = "";
    emptyState.classList.remove("hidden");
    emptyState.classList.add("visible");
    return;
  }

  emptyState.classList.add("hidden");
  emptyState.classList.remove("visible");

  cardsGrid.innerHTML = items
    .map(
      (item) => `
        <article class="card">
          <img class="card__image" src="${item.image}" alt="Imagen de ${item.title}" loading="lazy" decoding="async">
          <div class="card__body">
            <div class="card__meta">
              <span>${getCategoryLabel(item.category)}</span>
              <span class="card__price">${item.price}</span>
            </div>
            <h3>${item.title}</h3>
            <p>${item.description}</p>
            <div class="card__tags">
              ${item.tags.map((tag) => `<span class="card__tag">${tag}</span>`).join("")}
            </div>
            <div class="card__actions">
              <button type="button" class="card__button card__button--primary" data-action="details" data-id="${item.id}">Ver detalle</button>
              <button type="button" class="card__button card__button--ghost" data-action="highlight" data-id="${item.id}">Guardar</button>
            </div>
          </div>
        </article>
      `
    )
    .join("");
}

function applyFilters() {
  const filtered = catalog.filter((item) => {
    const matchesCategory = activeCategory === "all" || item.category === activeCategory;
    const searchableText = [
      item.title,
      item.category,
      getCategoryLabel(item.category),
      item.location,
      item.price,
      item.note,
      item.description,
      ...(item.tags || [])
    ]
      .join(" ")
      .toLowerCase();

    const matchesSearch = searchableText.includes(searchTerm.toLowerCase());

    return matchesCategory && matchesSearch;
  });

  renderCards(filtered);
}

function setupEvents() {
  searchInput.addEventListener("input", (event) => {
    searchTerm = event.target.value.trim();
    applyFilters();
  });

  categoryFilter.addEventListener("change", (event) => {
    activeCategory = event.target.value;
    syncChips();
    applyFilters();
  });

  chipContainer.addEventListener("click", (event) => {
    const chip = event.target.closest("[data-category]");
    if (!chip) return;

    activeCategory = chip.dataset.category;
    categoryFilter.value = activeCategory;
    syncChips();
    applyFilters();
  });

  cardsGrid.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button) return;

    const id = Number(button.dataset.id);
    const action = button.dataset.action;
    const selectedItem = catalog.find((item) => item.id === id);

    if (!selectedItem) return;

    if (action === "details") {
      openDetails(selectedItem);
    }

    if (action === "highlight") {
      button.textContent = "Guardado";
      button.disabled = true;
    }
  });

  closeModal.addEventListener("click", () => detailModal.close());
  detailModal.addEventListener("click", (event) => {
    if (event.target === detailModal) {
      detailModal.close();
    }
  });

  navToggle.setAttribute("aria-expanded", "false");
  navToggle.addEventListener("click", () => {
    const isOpen = mainNav.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", String(isOpen));
  });

  mainNav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      mainNav.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    });
  });

  contactForm.addEventListener("submit", handleSubmit);
}

function syncChips() {
  document.querySelectorAll(".chip").forEach((chip) => {
    chip.classList.toggle("active", chip.dataset.category === activeCategory);
  });
}

function openDetails(item) {
  modalContent.innerHTML = `
    <img src="${item.image}" alt="Imagen de ${item.title}">
    <span class="eyebrow">${getCategoryLabel(item.category)} · ${item.location}</span>
    <h2>${item.title}</h2>
    <p class="modal__price">${item.price}</p>
    <p class="modal__note">${item.note}</p>
    <p>${item.description}</p>
    <div class="modal__tags">
      ${item.tags.map((tag) => `<span class="chip">#${tag}</span>`).join("")}
    </div>
    <p>
      Esta tarjeta está pensada para mostrar el producto con una presentación más limpia, elegante y comercial.
    </p>
  `;

  detailModal.showModal();
}

function handleSubmit(event) {
  event.preventDefault();

  const formData = new FormData(contactForm);
  const payload = normalizeFormData(Object.fromEntries(formData.entries()));
  const errors = validateForm(payload);

  clearErrors();

  if (Object.keys(errors).length > 0) {
    renderErrors(errors);
    formSuccess.classList.add("hidden");
    return;
  }

  formSuccess.classList.remove("hidden");
  console.log("Solicitud simulada de cafetería:", payload);
  contactForm.reset();
}

function validateForm(data) {
  const errors = {};

  if (!data.name || data.name.length < 4) {
    errors.name = "Escribe un nombre válido con al menos 4 caracteres.";
  }

  if (!/^\S+@\S+\.\S+$/.test(data.email || "")) {
    errors.email = "Ingresa un correo electrónico válido.";
  }

  if (!/^\d{7,15}$/.test(data.phone || "")) {
    errors.phone = "El teléfono debe tener entre 7 y 15 dígitos.";
  }

  if (!/^\d+$/.test(data.guests) || Number(data.guests) < 1 || Number(data.guests) > 20) {
    errors.guests = "Indica entre 1 y 20 personas.";
  }

  if (!data.service) {
    errors.service = "Selecciona el tipo de solicitud.";
  }

  if (!data.message || data.message.length < 12) {
    errors.message = "El mensaje debe tener al menos 12 caracteres.";
  }

  return errors;
}

function clearErrors() {
  formFields.forEach((field) => {
    const error = document.getElementById(`error${capitalize(field)}`);
    if (error) {
      error.textContent = "";
    }
  });
}

function renderErrors(errors) {
  Object.entries(errors).forEach(([field, message]) => {
    const targetId = `error${capitalize(field)}`;
    const target = document.getElementById(targetId);
    if (target) target.textContent = message;
  });
}

function animateCounters() {
  const counters = document.querySelectorAll("[data-counter]");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (reduceMotion) {
    counters.forEach((counter) => {
      counter.textContent = counter.dataset.counter;
    });
    return;
  }

  counters.forEach((counter) => {
    const target = Number(counter.dataset.counter);
    let current = 0;
    const increment = Math.max(1, Math.ceil(target / 50));

    const timer = setInterval(() => {
      current += increment;
      if (current >= target) {
        counter.textContent = target;
        clearInterval(timer);
        return;
      }
      counter.textContent = current;
    }, 20);
  });
}

function normalizeFormData(data) {
  return {
    name: (data.name || "").trim(),
    email: (data.email || "").trim(),
    phone: (data.phone || "").replace(/\D/g, ""),
    guests: (data.guests || "").replace(/\D/g, ""),
    service: (data.service || "").trim(),
    message: (data.message || "").trim()
  };
}

function getCategoryLabel(category) {
  return categoryLabels[category] ?? capitalize(category);
}

function capitalize(value) {
  if (!value) {
    return "";
  }

  return value.charAt(0).toUpperCase() + value.slice(1);
}

init();
