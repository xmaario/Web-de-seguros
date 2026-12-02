/* UnpackInsurance shared site script. No dependencies. */
(function () {
  "use strict";

  document.documentElement.classList.remove("no-js");

  /* When shown inside a preview frame, start each page at the top. */
  if (window.self !== window.top && !window.location.hash) {
    window.addEventListener("load", function () {
      window.scrollTo(0, 0);
      try {
        document.body.scrollIntoView({ block: "start" });
      } catch (e) {}
    });
  }

  /* Mobile navigation toggle */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("is-open", !open);
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
        toggle.focus();
      }
    });
  }

  /* Current year in footer */
  var yearEls = document.querySelectorAll("[data-year]");
  for (var i = 0; i < yearEls.length; i++) {
    yearEls[i].textContent = String(new Date().getFullYear());
  }

  /* Shared form validation helper (used by contact form and calculator) */
  function setFieldError(field, message) {
    var errorEl = document.getElementById(field.id + "-error");
    if (message) {
      field.setAttribute("aria-invalid", "true");
      if (errorEl) {
        errorEl.textContent = message;
        errorEl.hidden = false;
      }
    } else {
      field.removeAttribute("aria-invalid");
      if (errorEl) errorEl.hidden = true;
    }
  }
  window.SiteForms = { setFieldError: setFieldError };




  document.documentElement.classList.add("js-ready");

  /* Interactive coverage explainer on the home page */
  var scene = document.querySelector(".scene");
  if (scene) {
    var chips = document.querySelectorAll(".explainer-chips .chip");
    var captions = document.querySelectorAll(".explainer-captions li");
    var setCoverage = function (cov) {
      scene.setAttribute("data-active", cov);
      Array.prototype.forEach.call(chips, function (c) {
        c.setAttribute("aria-pressed", String(c.getAttribute("data-cov") === cov));
      });
      Array.prototype.forEach.call(captions, function (li) {
        li.classList.toggle("is-active", li.getAttribute("data-for") === cov);
      });
    };
    Array.prototype.forEach.call(chips, function (c) {
      c.addEventListener("click", function () { setCoverage(c.getAttribute("data-cov")); });
    });
    setCoverage("liability");
  }

  /* Deductible slider (illustrative) */
  var range = document.getElementById("ded-range");
  if (range) {
    var REPAIR = 4000;
    var money = function (n) { return "$" + n.toLocaleString("en-US"); };
    var updateDeductible = function () {
      var d = parseInt(range.value, 10);
      var you = Math.min(d, REPAIR);
      var pctYou = (you / REPAIR) * 100;
      document.getElementById("ded-out").textContent = money(d);
      document.getElementById("ded-you").textContent = money(you);
      document.getElementById("ded-ins").textContent = money(REPAIR - you);
      document.querySelector(".ded-you").style.width = pctYou + "%";
      document.querySelector(".ded-ins").style.width = (100 - pctYou) + "%";
      var min = parseInt(range.min, 10), max = parseInt(range.max, 10);
      document.querySelector(".ded-dot").style.left = (8 + ((d - min) / (max - min)) * 84) + "%";
    };
    range.addEventListener("input", updateDeductible);
    updateDeductible();
  }

  /* Reading progress bar and table of contents rail on guides */
  var article = document.querySelector("article.prose");
  if (article && document.querySelector(".byline")) {
    var bar = document.createElement("div");
    bar.className = "read-progress";
    bar.setAttribute("aria-hidden", "true");
    bar.innerHTML = "<span></span>";
    document.body.appendChild(bar);
    var fill = bar.firstChild;
    var onRead = function () {
      var rect = article.getBoundingClientRect();
      var total = rect.height - window.innerHeight;
      var done = total > 0 ? Math.min(Math.max(-rect.top / total, 0), 1) : 1;
      fill.style.transform = "scaleX(" + done + ")";
    };
    window.addEventListener("scroll", onRead, { passive: true });
    window.addEventListener("resize", onRead);
    onRead();

    var toc = article.querySelector(".toc ol");
    if (toc) {
      var rail = document.createElement("nav");
      rail.className = "toc-rail";
      rail.setAttribute("aria-label", "On this page (sidebar)");
      rail.innerHTML = "<p>On this page</p>" + toc.outerHTML;
      /* Keep the sidebar in reading order (right after the in-page contents) and out of the footer. */
      var inlineToc = article.querySelector(".toc");
      inlineToc.parentNode.insertBefore(rail, inlineToc.nextSibling);
      document.documentElement.classList.add("has-toc-rail");
      var footer = document.querySelector(".site-footer");
      if (footer && "IntersectionObserver" in window) {
        new IntersectionObserver(function (entries) {
          rail.classList.toggle("is-hidden", entries[0].isIntersecting);
        }).observe(footer);
      }
      var links = rail.querySelectorAll("a");
      var sections = Array.prototype.map.call(links, function (a) {
        return document.getElementById(a.getAttribute("href").slice(1));
      });
      if ("IntersectionObserver" in window) {
        var spy = new IntersectionObserver(function (entries) {
          entries.forEach(function (entry) {
            if (!entry.isIntersecting) return;
            var id = entry.target.id;
            Array.prototype.forEach.call(links, function (a) {
              var on = a.getAttribute("href") === "#" + id;
              a.classList.toggle("is-current", on);
              if (on) { a.setAttribute("aria-current", "location"); } else { a.removeAttribute("aria-current"); }
            });
          });
        }, { rootMargin: "0px 0px -70% 0px" });
        sections.forEach(function (s) { if (s) spy.observe(s); });
      }
    }
  }

  /* Header shadow once the page is scrolled */
  var header = document.querySelector(".site-header");
  if (header) {
    var onScroll = function () {
      header.classList.toggle("is-scrolled", window.scrollY > 8);
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* Gentle fade-in of sections as they scroll into view */
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  /* Disabled after the December 2026 design review: content should be visible
     immediately for readers, crawlers and screenshots. */
  if (false && !reduceMotion && "IntersectionObserver" in window) {
    var targets = document.querySelectorAll(
      ".tile, .trust-item, .steps li, .card, .section-title, .section-sub, .takeaways, .toc, .guide-art, .related h2, .glossary dt, .form, .result"
    );
    if (targets.length) {
      document.documentElement.classList.add("js-anim");
      var observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            var el = entry.target;
            el.classList.add("is-visible");
            observer.unobserve(el);
            /* Once shown, drop the animation classes so hover effects work normally */
            window.setTimeout(function () {
              el.classList.remove("reveal", "is-visible");
              el.style.removeProperty("--reveal-delay");
            }, 1300);
          }
        });
      }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
      Array.prototype.forEach.call(targets, function (el) {
        var siblings = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
        el.style.setProperty("--reveal-delay", Math.min(siblings, 5) * 0.07 + "s");
        el.classList.add("reveal");
        observer.observe(el);
      });
      /* Never hide content when printing */
      window.addEventListener("beforeprint", function () {
        document.documentElement.classList.remove("js-anim");
      });
    }
  }

  /* Guide search on the guides page: filters the cards as you type. */
  var searchInput = document.getElementById("guide-search-input");
  if (searchInput) {
    var cards = Array.prototype.slice.call(document.querySelectorAll(".page-collection .card"));
    var headings = Array.prototype.slice.call(document.querySelectorAll(".page-collection h2.section-title"));
    var status = document.getElementById("guide-search-status");
    var glossaryList = document.getElementById("glossary-matches");
    var glossary = [];
    try {
      glossary = JSON.parse(document.getElementById("glossary-data").textContent);
    } catch (e) {}
    searchInput.addEventListener("input", function () {
      var q = searchInput.value.trim().toLowerCase();
      var shown = 0;
      cards.forEach(function (card) {
        var match = !q || card.textContent.toLowerCase().indexOf(q) !== -1;
        card.hidden = !match;
        if (match) shown++;
      });
      /* Topic headings: hide with their card grid when nothing in it matches */
      Array.prototype.forEach.call(document.querySelectorAll(".page-collection .topic-title"), function (h) {
        var grid = h.nextElementSibling;
        var any = grid && grid.querySelector(".card:not([hidden])");
        h.hidden = !any;
        if (grid) grid.hidden = !any;
      });
      /* Category headings: hide when no card matches before the next category */
      headings.forEach(function (h) {
        var any = false;
        for (var el = h.nextElementSibling; el && !el.matches("h2.section-title"); el = el.nextElementSibling) {
          if (el.querySelector && el.querySelector(".card:not([hidden])")) { any = true; break; }
        }
        h.hidden = !any;
      });
      /* Matching glossary terms, shown as links under the search box */
      var termsShown = 0;
      if (glossaryList) {
        glossaryList.innerHTML = "";
        if (q.length >= 2) {
          glossary.filter(function (t) {
            return t.name.toLowerCase().indexOf(q) !== -1;
          }).concat(glossary.filter(function (t) {
            return t.name.toLowerCase().indexOf(q) === -1 && t.text.toLowerCase().indexOf(q) !== -1;
          })).slice(0, 4).forEach(function (t) {
            var li = document.createElement("li");
            var a = document.createElement("a");
            a.href = "../glossary#" + t.id;
            a.textContent = t.name;
            li.appendChild(document.createTextNode("Glossary: "));
            li.appendChild(a);
            glossaryList.appendChild(li);
            termsShown++;
          });
        }
        glossaryList.hidden = !termsShown;
      }
      var termsText = termsShown ? " · " + termsShown + (termsShown === 1 ? " glossary term" : " glossary terms") : "";
      status.textContent = q ? (shown ? shown + (shown === 1 ? " guide found" : " guides found") + termsText
        : (termsShown ? "No guides match" + termsText : "No guides match. Try another word.")) : "";
    });

    /* Search icon in the header links here with #search; ?q= pre-fills the box */
    var params = new URLSearchParams(window.location.search);
    if (params.get("q")) {
      searchInput.value = params.get("q");
      searchInput.dispatchEvent(new Event("input"));
    }
    if (window.location.hash === "#search" || params.get("q")) {
      var focusSearch = function () { searchInput.focus(); };
      focusSearch();
      window.addEventListener("load", function () { window.setTimeout(focusSearch, 50); });
    }
  }

  /* Contact form.
   * Sends to the form service URL in the form's data-endpoint attribute (/api/contact, handled by src/worker.js).
   * If no endpoint is set, the form stays hidden and only the email option is shown. */
  var contactForm = document.getElementById("contact-form");
  var confirmation = document.getElementById("contact-confirmation");
  var fallback = document.getElementById("contact-fallback");
  var formError = document.getElementById("form-error");

  if (contactForm && confirmation) {
    var endpoint = (contactForm.getAttribute("data-endpoint") || "").trim();

    if (/^(https:\/\/|\/)/.test(endpoint)) {
      if (contactForm.elements.started) contactForm.elements.started.value = String(Date.now());
      contactForm.hidden = false;
      contactForm.setAttribute("action", endpoint);
      if (fallback) fallback.hidden = true;
    }

    contactForm.addEventListener("submit", function (event) {
      event.preventDefault();

      var name = contactForm.elements.name;
      var email = contactForm.elements.email;
      var message = contactForm.elements.message;
      var privacy = contactForm.elements.privacy_consent;
      var firstInvalid = null;

      var checks = [
        [name, name.value.trim() ? "" : "Please enter your name."],
        [email, /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value.trim()) ? "" : "Please enter a valid email address."],
        [message, message.value.trim() ? "" : "Please enter a message."],
        [privacy, privacy.checked ? "" : "Please confirm that you agree to the Privacy Policy."]
      ];

      checks.forEach(function (check) {
        setFieldError(check[0], check[1]);
        if (check[1] && !firstInvalid) firstInvalid = check[0];
      });

      if (firstInvalid) {
        firstInvalid.focus();
        return;
      }

      var button = contactForm.querySelector('button[type="submit"]');
      button.disabled = true;
      if (formError) formError.hidden = true;

      fetch(endpoint, {
        method: "POST",
        body: new FormData(contactForm),
        headers: { Accept: "application/json" }
      })
        .then(function (response) {
          if (!response.ok) throw new Error("Request failed");
          contactForm.reset();
          contactForm.hidden = true;
          confirmation.hidden = false;
          confirmation.focus();
        })
        .catch(function () {
          if (formError) {
            formError.hidden = false;
            formError.focus && formError.focus();
          }
        })
        .then(function () {
          button.disabled = false;
        });
    });
  }
})();

/* Copy a guide's questions checklist (progressive enhancement: the button stays hidden without JS).
   The copied text carries the page title and link so it still makes sense when pasted into a message. */
(function () {
  var buttons = document.querySelectorAll("[data-copy-list]");
  if (!buttons.length || !navigator.clipboard) return;
  var status = document.createElement("p");
  status.className = "sr-only";
  status.setAttribute("role", "status");
  status.setAttribute("aria-live", "polite");
  document.body.appendChild(status);
  var h1 = document.querySelector("h1");
  var pageTitle = h1 ? h1.textContent.trim() : document.title;
  var pageUrl = location.origin + location.pathname;
  Array.prototype.forEach.call(buttons, function (btn) {
    var list = btn.parentNode.querySelector("ol");
    if (!list) return;
    var label = btn.textContent;
    var timer;
    var reset = function () { btn.textContent = label; };
    btn.hidden = false;
    btn.addEventListener("click", function () {
      var items = list.querySelectorAll("li");
      var text = pageTitle + "\n" + Array.prototype.map.call(items, function (li, i) {
        return (i + 1) + ". " + li.textContent.replace(/\s+/g, " ").trim();
      }).join("\n") + "\n" + pageUrl;
      clearTimeout(timer);
      navigator.clipboard.writeText(text).then(function () {
        btn.textContent = "Copied";
        status.textContent = items.length + " items copied with the page link.";
        timer = setTimeout(reset, 2500);
      }, function () {
        var range = document.createRange();
        range.selectNodeContents(list);
        var sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        btn.textContent = "Selected. Copy it manually";
        status.textContent = "Copy failed. The list is selected so you can copy it yourself.";
        timer = setTimeout(reset, 4000);
      });
    });
  });
})();

/* Phones: a "Contents" shortcut appears once the in-page contents have scrolled away. */
(function () {
  var toc = document.getElementById("contents");
  if (!toc || !("IntersectionObserver" in window)) return;
  var jump = document.createElement("a");
  jump.className = "toc-jump";
  jump.href = "#contents";
  jump.textContent = "Contents";
  document.body.appendChild(jump);
  jump.addEventListener("click", function () {
    var d = toc.querySelector("details");
    if (d) d.open = true;
  });
  var pastToc = false, atFooter = false;
  var update = function () { jump.classList.toggle("is-shown", pastToc && !atFooter); };
  new IntersectionObserver(function (e) {
    pastToc = !e[0].isIntersecting && e[0].boundingClientRect.top < 0;
    update();
  }).observe(toc);
  var footer = document.querySelector(".site-footer");
  if (footer) new IntersectionObserver(function (e) { atFooter = e[0].isIntersecting; update(); }).observe(footer);
})();

/* State picker on the minimums table: open the state's page, or jump to its row. */
(function () {
  var form = document.querySelector("[data-state-picker]");
  if (!form) return;
  var select = form.querySelector("select");
  form.hidden = false;
  Array.prototype.forEach.call(document.querySelectorAll(".table-wrap tbody th[scope='row']"), function (th) {
    th.id = "state-" + th.textContent.trim().toLowerCase().replace(/[^a-z]+/g, "-").replace(/^-|-$/g, "");
  });
  select.addEventListener("change", function () {
    var v = select.value;
    if (!v) return;
    if (v.charAt(0) === "#") {
      var row = document.getElementById(v.slice(1));
      if (row) {
        row.scrollIntoView({ behavior: "smooth", block: "center" });
        var tr = row.parentNode;
        tr.classList.add("is-picked");
        setTimeout(function () { tr.classList.remove("is-picked"); }, 2500);
      }
    } else {
      window.location.href = v;
    }
  });
})();
