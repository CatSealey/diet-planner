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

document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("[data-meal-filter-form]");
  if (form) {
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