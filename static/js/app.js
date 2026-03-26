(() => {
  const now = new Date();
  const hour = now.getHours();
  const greeting =
    hour < 12 ? "Good morning" : hour < 18 ? "Good afternoon" : "Good evening";

  document.querySelectorAll("[data-hp-greeting]").forEach((el) => {
    el.textContent = greeting;
  });

  const dateFmt = new Intl.DateTimeFormat(undefined, {
    weekday: "short",
    year: "numeric",
    month: "short",
    day: "2-digit",
  });
  document.querySelectorAll("[data-hp-date]").forEach((el) => {
    el.textContent = dateFmt.format(now);
  });

  // Sidebar active link highlight
  const path = window.location.pathname.replace(/\/+$/, "") || "/";
  document.querySelectorAll("[data-hp-nav] a[href]").forEach((a) => {
    const href = (a.getAttribute("href") || "").replace(/\/+$/, "") || "/";
    if (href === path) a.classList.add("active");
  });

  // Table search (optional)
  document.querySelectorAll("[data-hp-table-search]").forEach((input) => {
    const tableId = input.getAttribute("data-hp-table-search");
    const table = tableId ? document.getElementById(tableId) : null;
    if (!table) return;

    input.addEventListener("input", () => {
      const q = (input.value || "").toLowerCase().trim();
      table.querySelectorAll("tbody tr").forEach((tr) => {
        const text = (tr.textContent || "").toLowerCase();
        tr.style.display = !q || text.includes(q) ? "" : "none";
      });
    });
  });
})();

