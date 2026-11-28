// Photo lightbox. Mar's gallery has its own list of 20 photos and captions in the
// page (one set per language), so this file stays shared. Every other photo group
// (Brisa, Sol, garden, island, day trips) opens its own visible photos, captioned
// with their alt text.
const photoData = JSON.parse(document.getElementById("photo-data").textContent);
const marPhotos = photoData.captions.map((alt, i) => ({
  src: `/img/mar/${String(i + 1).padStart(2, "0")}.webp`,
  alt,
}));

const box = document.querySelector(".lightbox");
const img = box.querySelector("img");
const caption = box.querySelector("figcaption");
let photos = marPhotos;
let current = 0;
let opener = null;

function show(i) {
  current = (i + photos.length) % photos.length;
  box.classList.toggle("single", photos.length < 2);
  img.src = photos[current].src;
  img.alt = photos[current].alt;
  caption.textContent = photos.length > 1
    ? `${photos[current].alt} (${current + 1} ${photoData.of} ${photos.length})`
    : photos[current].alt;
  // Warm the cache for the next photo so stepping through feels instant.
  new Image().src = photos[(current + 1) % photos.length].src;
}

function openViewer(list, index, from) {
  photos = list;
  opener = from;
  show(index);
  box.showModal();
}

// Each apartment's floor plan is a hidden <img class="plan-img"> after its photos: the
// "Floor plan" button opens it, and stepping through the photos ends on it.
const marPlan = document.querySelector("[data-gallery] .plan-img");
if (marPlan) marPhotos.push({ src: marPlan.getAttribute("src"), alt: marPlan.alt });
const marPlanBtn = marPlan?.closest(".apt").querySelector(".btn-plan");
marPlanBtn?.addEventListener("click", () => openViewer(marPhotos, marPhotos.length - 1, marPlanBtn));

document.querySelectorAll("[data-gallery] .g").forEach((btn) => {
  btn.addEventListener("click", () => openViewer(marPhotos, Number(btn.dataset.index), btn));
});

// Thumbnails end in "-sm"; the full-size file has the same name without it.
const fullSize = (src) => src.replace(/-sm\.webp$/, ".webp").replace(/-md\.webp$/, ".webp");

const groups = [
  ...document.querySelectorAll(".apt-single"),
  ...document.querySelectorAll(".garden-photos"),
  ...document.querySelectorAll(".things"),
  ...document.querySelectorAll(".trips"),
];
groups.forEach((group) => {
  const imgs = [...group.querySelectorAll("img")];
  const list = imgs.map((el) => ({ src: fullSize(el.getAttribute("src")), alt: el.alt }));
  const planBtn = group.closest(".apt")?.querySelector(".btn-plan");
  planBtn?.addEventListener("click", () => openViewer(list, list.length - 1, planBtn));
  imgs.forEach((el, i) => {
    el.classList.add("zoomable");
    el.tabIndex = 0;
    el.setAttribute("role", "button");
    el.addEventListener("click", () => openViewer(list, i, el));
    el.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openViewer(list, i, el); }
    });
  });
});

box.querySelector(".lb-prev").addEventListener("click", () => show(current - 1));
box.querySelector(".lb-next").addEventListener("click", () => show(current + 1));
box.querySelector(".lb-close").addEventListener("click", () => box.close());
box.addEventListener("close", () => opener?.focus());

box.addEventListener("keydown", (e) => {
  if (e.key === "ArrowRight") show(current + 1);
  if (e.key === "ArrowLeft") show(current - 1);
});

// Click on the dark area (not the photo or buttons) closes it.
box.addEventListener("click", (e) => {
  if (e.target === box || e.target.tagName === "FIGURE") box.close();
});

let touchX = null;
box.addEventListener("touchstart", (e) => { touchX = e.touches[0].clientX; }, { passive: true });
box.addEventListener("touchend", (e) => {
  if (touchX === null) return;
  const dx = e.changedTouches[0].clientX - touchX;
  if (Math.abs(dx) > 50) show(current + (dx < 0 ? 1 : -1));
  touchX = null;
});

// Close the language menu when clicking anywhere else.
const langs = document.querySelector(".langs");
document.addEventListener("click", (e) => {
  if (langs && langs.open && !langs.contains(e.target)) langs.open = false;
});

// On phones the day trips start folded to keep the page short; on wider screens they are always open.
const trips = document.querySelector(".trips-details");
if (trips) {
  const small = window.matchMedia("(max-width: 600px)");
  const sync = () => { if (!small.matches) trips.open = true; };
  if (small.matches) trips.open = false;
  small.addEventListener("change", sync);
}

// Enquiry form: builds a complete message in the page's language and opens it in
// WhatsApp or the email app. There is no server; nothing is stored.
const form = document.getElementById("enquiry");
if (form) {
  const t = JSON.parse(document.getElementById("enquiry-data").textContent);
  const note = form.querySelector(".enquiry-note");
  const lang = document.documentElement.lang;
  const fmt = (v) => new Intl.DateTimeFormat(lang, { day: "numeric", month: "long", year: "numeric" })
    .format(new Date(v + "T12:00:00"));
  let channel = "whatsapp";
  form.querySelectorAll("[data-send]").forEach((b) => b.addEventListener("click", () => { channel = b.dataset.send; }));

  // Departure can't be before arrival; default it to a week later.
  const arr = form.arrival, dep = form.departure;
  arr.min = new Date().toISOString().slice(0, 10);
  arr.addEventListener("change", () => {
    dep.min = arr.value;
    if (arr.value && (!dep.value || dep.value <= arr.value)) {
      const d = new Date(arr.value + "T12:00:00"); d.setDate(d.getDate() + 7);
      dep.value = d.toISOString().slice(0, 10);
    }
  });

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    note.textContent = "";
    if (!arr.value || !dep.value) { note.textContent = t.errDates; return; }
    const nights = Math.round((new Date(dep.value) - new Date(arr.value)) / 86400000);
    if (nights <= 0) { note.textContent = t.errOrder; return; }
    const v = form.apartment.value;
    const apt = v === "any" ? t.any : v === "house" ? t.house : v;
    const lines = [
      t.greeting, "",
      `${t.apartment}: ${apt}`,
      `${t.arrival}: ${fmt(arr.value)}`,
      `${t.departure}: ${fmt(dep.value)} (${nights} ${t.nights})`,
      `${t.adults}: ${form.adults.value || 0}`,
    ];
    if (Number(form.children.value) > 0) lines.push(`${t.children}: ${form.children.value}`);
    if (form.pet.checked) lines.push(`${t.pet}: ${t.yes}`);
    if (form.name.value.trim()) lines.push(`${t.name}: ${form.name.value.trim()}`);
    if (form.message.value.trim()) lines.push("", form.message.value.trim());
    const text = lines.join("\n");
    // 7 nights if any night falls between 15 July and 15 August, otherwise 5.
    const high = (() => {
      for (let d = new Date(arr.value + "T12:00:00"); d < new Date(dep.value + "T12:00:00"); d.setDate(d.getDate() + 1)) {
        const md = (d.getMonth() + 1) * 100 + d.getDate();
        if (md >= 715 && md <= 815) return true;
      }
      return false;
    })();
    const min = high ? 7 : 5;
    if (nights < min) note.textContent = t.noteMin.replace("{min}", min);
    const url = channel === "email"
      ? `mailto:info@casa-siesta.org?subject=${encodeURIComponent(t.subject)}&body=${encodeURIComponent(text)}`
      : `https://wa.me/38598830940?text=${encodeURIComponent(text)}`;
    if (channel === "email") window.location.href = url; else window.open(url, "_blank", "noopener");
  });
}
