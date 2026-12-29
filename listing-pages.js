(() => {
  // Stripe Payment Links, keyed by the Featured price shown on the page.
  // Test links only ever run off the live site; live links only ever run on it.
  // A price with no link falls back to registering interest through the form.
  const LIVE_PAYMENT_LINKS = { "4.99": "", "49.99": "", "9.99": "", "99": "" };
  const TEST_PAYMENT_LINKS = { "4.99": "", "49.99": "", "9.99": "", "99": "" };
  const isLiveSite = /^(www\.)?surfbooker\.com$/.test(window.location.hostname);
  const paymentLinks = isLiveSite ? LIVE_PAYMENT_LINKS : TEST_PAYMENT_LINKS;
  const form = document.getElementById("school-listing-enquiry-form");
  const status = document.getElementById("school-listing-enquiry-status");
  const prefill = new URLSearchParams(window.location.search);
  // Each page sets its own Featured prices on the .plan-grid element.
  const { monthly, yearly } = document.querySelector(".plan-grid").dataset;
  const region = prefill.get("region") || "";
  if (/^[A-Za-z -]{2,40}$/.test(region)) form.elements.namedItem("region").value = region.replace(/-/g, " ");
  const encode = (data) => Object.keys(data).map((key) => encodeURIComponent(key) + "=" + encodeURIComponent(data[key])).join("&");
  const cards = Array.from(document.querySelectorAll(".plan-card"));
  const billingButtons = Array.from(document.querySelectorAll("[data-billing]"));
  const planInput = document.getElementById("listingPlan");
  const billingInput = document.getElementById("billingFrequency");
  const note = document.getElementById("selectedPlanNote");
  const price = document.getElementById("featuredPrice");
  const term = document.getElementById("featuredTerm");
  const saving = document.getElementById("savingText");
  const featuredButton = document.querySelector('[data-select="featured"]');
  const businessType = form.elements.namedItem("business_type").value;
  const paymentUrl = () => {
    const link = paymentLinks[billing === "yearly" ? yearly : monthly];
    if (!link) return "";
    const url = new URL(link);
    // Shows on the payment in Stripe, so we know which kind of business paid.
    url.searchParams.set("client_reference_id", businessType);
    return url.href;
  };
  const paymentNote = document.createElement("p");
  paymentNote.className = "plan-payment-note";
  paymentNote.textContent = "Secure payment by Stripe. Renews automatically until you cancel.";
  let pendingListing = false;
  let selectedPlan = "standard";
  let billing = "monthly";
  const syncPlans = () => {
    cards.forEach((card) => card.classList.toggle("selected", card.dataset.plan === selectedPlan));
    planInput.value = selectedPlan;
    billingInput.value = billing;
    price.textContent = "£" + (billing === "yearly" ? yearly : monthly);
    term.textContent = billing === "yearly" ? "per year" : "per month";
    saving.textContent = billing === "yearly" ? "You save 17% versus monthly" : "Pay yearly and save 17%";
    const canPay = Boolean(paymentUrl());
    featuredButton.firstElementChild.textContent = canPay
      ? "Pay £" + (billing === "yearly" ? yearly + " per year" : monthly + " per month")
      : "Register interest";
    if (canPay) featuredButton.after(paymentNote);
    else paymentNote.remove();
    note.innerHTML = selectedPlan === "featured"
      ? "<strong>Featured profile selected: £" + (billing === "yearly" ? yearly + " per year" : monthly + " per month") + ".</strong> Tell us about your business below. Online payments are paused. Leave your details to register interest without paying."
      : "<strong>Standard listing selected.</strong> Tell us about your business below.";
  };
  const choose = (plan) => {
    if (pendingListing) return;
    selectedPlan = plan;
    syncPlans();
    document.getElementById("listing-form-card").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    note.focus({ preventScroll: true });
  };
  document.querySelectorAll("[data-select]").forEach((button) => button.addEventListener("click", () => {
    const url = button.dataset.select === "featured" && !pendingListing && paymentUrl();
    if (url) window.location.assign(url);
    else choose(button.dataset.select);
  }));
  cards.forEach((card) => {
    card.addEventListener("click", (event) => { 
      if (event.target.closest("button")) return;
      // Only the button itself leaves for the payment page.
      if (card.dataset.plan === "featured" && paymentUrl()) return;
      choose(card.dataset.plan);
     });
  });
  billingButtons.forEach((button) => button.addEventListener("click", () => {
    if (pendingListing) return;
    billing = button.dataset.billing;
    billingButtons.forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
    syncPlans();
  }));
  syncPlans();
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (pendingListing) return;
    const data = Object.fromEntries(new FormData(form).entries());
    const controls = [...form.querySelectorAll('button, input:not([type="hidden"]), select, textarea'), ...billingButtons, ...document.querySelectorAll("[data-select]")].filter((control) => !control.disabled);
    pendingListing = true;
    controls.forEach((control) => { control.disabled = true; });
    status.textContent = data.listing_plan === "featured" ? "Registering your interest..." : "Sending your listing...";
    try {
      const response = await fetch("/", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: encode(data) });
      if (!response.ok) throw new Error("Submission failed");
      status.textContent = data.listing_plan === "featured"
        ? "Thanks. We’ve received your interest in a Featured profile. No payment was taken."
        : "Thanks. Your free listing has been received for review.";
      selectedPlan = "standard";
      billing = "monthly";
      form.reset();
      billingButtons.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.billing === billing)));
      syncPlans();
    } catch {
      status.textContent = "Your listing could not be sent. Your details are still here. Try again or email hello@surfbooker.com.";
    } finally {
      pendingListing = false;
      controls.forEach((control) => { control.disabled = false; });
    }
  });
})();
