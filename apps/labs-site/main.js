const header = document.querySelector(".site-header");
const toggle = document.querySelector(".menu-toggle");
const links = document.getElementById("nav-links");

if (header) {
  const updateHeader = () => {
    header.dataset.scrolled = String(window.scrollY > 12);
  };
  updateHeader();
  window.addEventListener("scroll", updateHeader, { passive: true });
}

if (header && toggle && links) {
  const setOpen = (open) => {
    header.dataset.menuOpen = String(open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "إغلاق القائمة" : "فتح القائمة");
    if (document.body.dataset.lang === "en") {
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    }
  };

  toggle.addEventListener("click", () => {
    setOpen(header.dataset.menuOpen !== "true");
  });

  links.addEventListener("click", (event) => {
    if (event.target instanceof Element && event.target.closest("a")) setOpen(false);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && header.dataset.menuOpen === "true") {
      setOpen(false);
      toggle.focus();
    }
  });

  document.addEventListener("click", (event) => {
    if (header.dataset.menuOpen !== "true") return;
    if (event.target instanceof Node && !header.contains(event.target)) setOpen(false);
  });
}

const reveals = document.querySelectorAll(".reveal");
if (reveals.length > 0) {
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        }
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.08 },
    );
    reveals.forEach((element) => observer.observe(element));
  } else {
    reveals.forEach((element) => element.classList.add("is-visible"));
  }
}
