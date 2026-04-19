function getActiveRestrictions(form) {
  return Array.from(form.querySelectorAll('input[name="restrictions"]:checked')).map((input) => input.value);
}

function getMealTags(card) {
  const rawTags = card.dataset.tags || "";
  if (!rawTags) {
    return [];
  }
  return rawTags.split(",").map((tag) => tag.trim()).filter(Boolean);
}

function updateMealFilters(form) {
  const activeRestrictions = getActiveRestrictions(form);
  const pickerBlocks = form.querySelectorAll("[data-picker-block]");

  pickerBlocks.forEach((block) => {
    const cards = block.querySelectorAll("[data-meal-card]");
    let visibleCount = 0;

    cards.forEach((card) => {
      const tags = getMealTags(card);
      const input = card.querySelector('input[type="checkbox"]');
      const matches = activeRestrictions.every((restriction) => tags.includes(restriction));

      card.classList.toggle("is-hidden", !matches);
      input.disabled = !matches;
      if (matches) {
        visibleCount += 1;
      }
    });

    const emptyNote = block.querySelector("[data-empty-note]");
    if (emptyNote) {
      emptyNote.classList.toggle("is-visible", visibleCount === 0);
    }
  });
}

function showPlanPage(targetPage) {
  const pages = document.querySelectorAll("[data-plan-page]");
  const tabs = document.querySelectorAll("[data-page-target]");

  pages.forEach((page) => {
    page.classList.toggle("is-active", page.dataset.planPage === targetPage);
  });

  tabs.forEach((tab) => {
    const isActive = tab.dataset.pageTarget === targetPage;
    tab.classList.toggle("is-active", isActive);
    tab.setAttribute("aria-selected", String(isActive));
  });
}

function updateRemovePersonButtons(list) {
  const rows = list.querySelectorAll("[data-person-row]");
  rows.forEach((row) => {
    const button = row.querySelector("[data-remove-person]");
    if (button) {
      button.hidden = rows.length === 1;
    }
  });
}

function buildPersonRow(index) {
  const row = document.createElement("div");
  row.className = "person-row";
  row.dataset.personRow = "true";
  row.innerHTML = `
    <div class="field-group">
      <label for="person_name_${index}">Name</label>
      <input id="person_name_${index}" name="person_names" type="text" placeholder="Person ${index + 1}">
    </div>
    <div class="field-group">
      <label for="person_calories_${index}">Daily calories</label>
      <input id="person_calories_${index}" name="person_calories" type="number" min="1200" max="4500" step="50" value="2200" required>
    </div>
    <button type="button" class="secondary-btn compact-btn person-remove-btn" data-remove-person>Remove</button>
  `;
  return row;
}

function setupPeopleEditor(form) {
  const list = form.querySelector("[data-people-list]");
  const addButton = form.querySelector("[data-add-person]");
  if (!list || !addButton) {
    return;
  }

  addButton.addEventListener("click", () => {
    const row = buildPersonRow(list.querySelectorAll("[data-person-row]").length);
    list.appendChild(row);
    updateRemovePersonButtons(list);
  });

  list.addEventListener("click", (event) => {
    const target = event.target;
    if (!(target instanceof HTMLElement) || !target.matches("[data-remove-person]")) {
      return;
    }
    const row = target.closest("[data-person-row]");
    if (row) {
      row.remove();
      updateRemovePersonButtons(list);
    }
  });

  updateRemovePersonButtons(list);
}

document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("[data-meal-filter-form]");
  if (form) {
    setupPeopleEditor(form);
    form.addEventListener("change", (event) => {
      if (event.target instanceof HTMLInputElement && event.target.name === "restrictions") {
        updateMealFilters(form);
      }
    });

    updateMealFilters(form);
  }

  const tabs = document.querySelectorAll("[data-page-target]");
  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      showPlanPage(tab.dataset.pageTarget);
    });
  });

  if (tabs.length > 0) {
    showPlanPage(tabs[0].dataset.pageTarget);
  }
});