document.documentElement.classList.add("has-js");

const menu = document.querySelector(".menu-toggle");
const navigation = document.querySelector("#site-nav");
const visitor = document.querySelector(".profile-visitor");

if (visitor) {
  const visitorHome = document.createComment("visitor-widget");
  visitor.after(visitorHome);
  const mobileLayout = window.matchMedia("(max-width: 740px)");
  const placeVisitor = () => {
    if (mobileLayout.matches) {
      document.querySelector("#main").after(visitor);
    } else {
      visitorHome.after(visitor);
    }
  };
  placeVisitor();
  mobileLayout.addEventListener("change", placeVisitor);
}

function closeMenu() {
  menu.setAttribute("aria-expanded", "false");
  menu.setAttribute("aria-label", "Open navigation");
  navigation.classList.remove("is-open");
}

menu.addEventListener("click", () => {
  const expanded = menu.getAttribute("aria-expanded") !== "true";
  menu.setAttribute("aria-expanded", String(expanded));
  menu.setAttribute("aria-label", expanded ? "Close navigation" : "Open navigation");
  navigation.classList.toggle("is-open", expanded);
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
    closeMenu();
    menu.focus();
  }
});

const search = document.querySelector("#paper-search");
if (search) {
  const year = document.querySelector("#year-filter");
  const topic = document.querySelector("#topic-filter");
  const reset = document.querySelector("#reset-filters");
  const papers = [...document.querySelectorAll(".publication")];
  const records = papers.map((element) => ({
    element,
    text: element.textContent.toLowerCase(),
    topics: element.dataset.topics.split(/\s+/),
  }));

  function filterPapers() {
    const query = search.value.trim().toLowerCase();
    let count = 0;
    records.forEach(({ element, text, topics }) => {
      const visible = query.split(/\s+/).every((term) => text.includes(term))
        && (!year.value || element.dataset.year === year.value)
        && (!topic.value || topics.includes(topic.value));
      element.hidden = !visible;
      if (visible) count += 1;
    });
    document.querySelector("#paper-count").textContent =
      `${count} publication${count === 1 ? "" : "s"}`;
    document.querySelector("#empty-results").hidden = count > 0;
    reset.hidden = !query && !year.value && !topic.value;
  }

  search.addEventListener("input", filterPapers);
  year.addEventListener("change", filterPapers);
  topic.addEventListener("change", filterPapers);
  reset.addEventListener("click", () => {
    search.value = "";
    year.value = "";
    topic.value = "";
    filterPapers();
    search.focus();
  });
}
