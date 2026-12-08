(() => {
  "use strict";

  const CART_KEY = "digino-cart";
  const THEME_KEY = "digino-theme";
  const digits = new Intl.NumberFormat("fa-IR");

  function readCart() {
    try {
      const parsed = JSON.parse(localStorage.getItem(CART_KEY) || "[]");
      return Array.isArray(parsed) ? parsed.filter((item) => item && typeof item.id === "string" && typeof item.name === "string" && Number.isFinite(item.price) && Number.isFinite(item.quantity) && item.quantity > 0) : [];
    } catch (error) {
      console.error("Unable to read the shopping cart.", error);
      return [];
    }
  }

  function writeCart(cart) {
    try {
      localStorage.setItem(CART_KEY, JSON.stringify(cart));
    } catch (error) {
      console.error("Unable to save the shopping cart.", error);
      showToast("ذخیره سبد خرید ممکن نشد. لطفاً فضای ذخیره‌سازی مرورگر را بررسی کن.");
    }
  }

  function formatPrice(price) {
    return `${digits.format(price)} تومان`;
  }

  function showToast(message) {
    const toast = document.querySelector(".toast");
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("show");
    window.clearTimeout(showToast.timeout);
    showToast.timeout = window.setTimeout(() => toast.classList.remove("show"), 2600);
  }

  function updateCartCount(cart) {
    const count = cart.reduce((total, item) => total + item.quantity, 0);
    document.querySelectorAll("[data-cart-count]").forEach((element) => {
      element.textContent = digits.format(count);
    });
  }

  function renderCart() {
    const container = document.querySelector("[data-cart-items]");
    if (!container) return;
    const cart = readCart();
    if (!cart.length) {
    container.innerHTML = `
      <div class="empty-cart">
        <span>🛍</span>
        <h2>سبدت هنوز خالیه</h2>
        <p>یک گجت خوب انتخاب کن تا اینجا ببینیش.</p>
      </div>`;    } else {
      container.innerHTML = cart.map((item) => `
        <article class="cart-item" data-cart-item="${escapeAttribute(item.id)}">
          <div class="cart-item-art" aria-hidden="true">✧</div>
          <div><h3>${escapeHtml(item.name)}</h3><small>${item.type === "subscription" ? "اشتراک دیجینو · انتخاب‌شده برای سبد خرید" : "ضمانت اصالت کالا · آماده ارسال"}</small></div>
          <strong class="cart-item-price">${formatPrice(item.price * item.quantity)}</strong>
          <div class="quantity-controls" aria-label="تعداد محصول">
            <button type="button" data-quantity="increase" data-id="${escapeAttribute(item.id)}" aria-label="افزایش تعداد">+</button>
            <span>${digits.format(item.quantity)}</span>
            <button type="button" data-quantity="decrease" data-id="${escapeAttribute(item.id)}" aria-label="کاهش تعداد">−</button>
            <button type="button" class="remove-item" data-remove-item="${escapeAttribute(item.id)}" aria-label="حذف ${escapeAttribute(item.name)}">×</button>
          </div>
        </article>`).join("");
    }
    const subtotal = cart.reduce((total, item) => total + item.price * item.quantity, 0);
    document.querySelectorAll("[data-cart-subtotal], [data-cart-total]").forEach((element) => {
      element.textContent = formatPrice(subtotal);
    });
    updateCartCount(cart);
  }

  function escapeHtml(value) {
    return value.replace(/[&<>"']/g, (character) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[character]);
  }

  function escapeAttribute(value) {
    return escapeHtml(String(value));
  }

  function setTheme(theme) {
    document.documentElement.dataset.theme = theme;
    document.querySelectorAll(".theme-icon").forEach((icon) => {
      icon.textContent = theme === "dark" ? "☀" : "☾";
    });
    document.querySelectorAll(".theme-toggle").forEach((button) => {
      button.setAttribute("aria-label", theme === "dark" ? "فعال کردن تم روشن" : "فعال کردن تم تیره");
    });
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", theme === "dark" ? "#11111b" : "#f7f8fc");
  }

  let savedTheme = "light";
  try {
    savedTheme = localStorage.getItem(THEME_KEY);
  } catch (error) {
    console.error("Unable to read the theme preference.", error);
  }
  setTheme(savedTheme === "dark" ? "dark" : "light");
  updateCartCount(readCart());
  renderCart();

  document.querySelectorAll(".theme-toggle").forEach((button) => {
    button.addEventListener("click", () => {
      const nextTheme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      setTheme(nextTheme);
      try {
        localStorage.setItem(THEME_KEY, nextTheme);
      } catch (error) {
        console.error("Unable to save the theme preference.", error);
      }
    });
  });

  const menuToggle = document.querySelector(".menu-toggle");
  const mainNav = document.querySelector(".main-nav");
  if (mainNav) {
    [
        ].forEach(({ href, label }) => {
      if (mainNav.querySelector(`a[href="${href}"]`)) return;
      const link = document.createElement("a");
      link.className = "nav-link";
      link.href = href;
      link.textContent = label;
      const productsLink = [...mainNav.querySelectorAll("a")].find(
        (link) => link.textContent.trim() === "محصولات");
        if (productsLink) productsLink.after(link);
      else mainNav.append(link);
    });
  }
  
  menuToggle?.addEventListener("click", () => {
    const expanded = menuToggle.getAttribute("aria-expanded") === "true";
    menuToggle.setAttribute("aria-expanded", String(!expanded));
    mainNav?.classList.toggle("open", !expanded);
  });
  mainNav?.querySelectorAll("a").forEach((link) => link.addEventListener("click", () => {
    mainNav.classList.remove("open");
    menuToggle?.setAttribute("aria-expanded", "false");
  }));

  const productDetails = {
    "nova-headphone": {
      name: "هدفون بی‌سیم نوا پرو", category: "صوتی و تصویری", visual: "visual-headphone", label: "NOVA / 01", badge: "پرفروش", price: 3490000, rating: "۴.۹", reviews: 24,
      summary: "صدایی شفاف، طراحی راحت و اتصال بی‌سیم پایدار؛ نوا پرو همراه خوبی برای موسیقی، کار و مسیرهای روزمره است.",
      description: "هدفون نوا پرو برای گوش‌دادن راحت در طول روز طراحی شده است. صدای متعادل، بالشتک‌های نرم و اتصال بی‌سیم پایدار کمک می‌کنند موسیقی و پادکست‌ها را با آرامش بیشتری دنبال کنی. طراحی سبک و جمع‌وجور آن، این هدفون را برای خانه و رفت‌وآمد روزانه مناسب می‌کند.",
      specs: [["نوع اتصال", "بی‌سیم بلوتوث"], ["کاربری", "موسیقی، تماس و استفاده روزمره"], ["طراحی", "روگوشی با بالشتک نرم"], ["اقلام همراه", "کابل شارژ و راهنمای استفاده"]],
      art: '<div class="mini-headphone"><i></i><b></b></div>'
    },
    "pulse-watch": {
      name: "ساعت هوشمند پالس S8", category: "گجت‌های پوشیدنی", visual: "visual-watch", label: "PULSE / 08", badge: "تازه رسیده", price: 5890000, rating: "۴.۸", reviews: 18,
      summary: "یک همراه هوشمند برای اعلان‌ها و فعالیت‌های روزانه؛ با طراحی سبک و نمایشگر خوانا.",
      description: "پالس S8 اعلان‌های روزانه و اطلاعات فعالیت را همیشه در دسترس نگه می‌دارد. طراحی خوش‌دست و بند راحت آن برای استفاده روزمره در نظر گرفته شده است. ساعت را با تلفن همراهت هماهنگ کن و بخش‌هایی از روزت را راحت‌تر مدیریت کن.",
      specs: [["نوع نمایشگر", "نمایشگر رنگی لمسی"], ["اتصال", "بلوتوث"], ["کاربری", "اعلان‌ها و پایش فعالیت روزانه"], ["بند", "بند قابل تنظیم"]],
      art: '<div class="mini-watch"><div class="watch-strap"></div><div class="watch-face"><span>10:08</span><i>◌</i></div></div>'
    },
    "echo-speaker": {
      name: "اسپیکر بلوتوثی اکو گو", category: "صوتی و تصویری", visual: "visual-speaker", label: "ECHO / GO", badge: "٪ ۱۵ تخفیف", price: 2290000, rating: "۴.۷", reviews: 12,
      summary: "موسیقی را هرجا که هستی همراه داشته باش؛ اسپیکر اکو گو جمع‌وجور و مناسب دورهمی‌های کوچک است.",
      description: "اکو گو صدایی دلنشین را در قالبی جمع‌وجور به فضای خانه و دورهمی‌ها می‌آورد. اتصال بی‌سیم، جابه‌جایی آسان و ظاهر ساده‌اش آن را به گزینه‌ای کاربردی برای گوش‌دادن روزانه تبدیل می‌کند.",
      specs: [["نوع اتصال", "بلوتوث"], ["کاربری", "پخش موسیقی"], ["طراحی", "قابل حمل"], ["ورودی شارژ", "USB"]],
      art: '<div class="mini-speaker"><span></span><i></i></div>'
    },
    "flow-charger": {
      name: "شارژر بی‌سیم فلو ۱۵ وات", category: "لوازم جانبی", visual: "visual-charger", label: "FLOW / QI", badge: "انتخاب هوشمند", price: 1190000, rating: "۴.۹", reviews: 9,
      summary: "شارژ بی‌سیم ساده و مرتب؛ گوشی سازگار را روی پد فلو بگذار و از میز خلوت‌تر لذت ببر.",
      description: "شارژر بی‌سیم فلو برای ساده‌تر کردن شارژ روزمره طراحی شده است. کافی است دستگاه سازگار با شارژ بی‌سیم را روی سطح شارژ قرار بدهی. طراحی مینیمال آن فضای کمی می‌گیرد و میز کارت را مرتب نگه می‌دارد.",
      specs: [["توان خروجی", "حداکثر ۱۵ وات"], ["نوع شارژ", "بی‌سیم"], ["سازگاری", "دستگاه‌های پشتیبانی‌کننده از شارژ بی‌سیم"], ["اقلام همراه", "پد شارژ"]],
      art: '<div class="mini-charger"><span>⚡</span></div>'
    },
    "ring-one": {
      name: "حلقه هوشمند رینگ وان", category: "گجت‌های پوشیدنی", visual: "visual-ring", label: "RING / ONE", badge: "جدید", price: 4750000, rating: "۴.۸", reviews: 7,
      summary: "فرمی مینیمال برای همراهی روزانه؛ رینگ وان راحتی یک اکسسوری سبک را با قابلیت‌های هوشمند ترکیب می‌کند.",
      description: "حلقه هوشمند رینگ وان با ظاهر مینیمال و وزن سبک برای همراهی روزمره طراحی شده است. پیش از سفارش، اندازه مناسب انگشت را با راهنمای سازگاری محصول بررسی کن.",
      specs: [["نوع محصول", "حلقه هوشمند"], ["طراحی", "مینیمال و سبک"], ["کاربری", "همراهی هوشمند روزمره"], ["راهنمای خرید", "انتخاب سایز مناسب پیش از سفارش"]],
      art: '<div class="mini-ring">◯</div>'
    },
    "lumen-lamp": {
      name: "چراغ هوشمند لومن مینی", category: "خانه هوشمند", visual: "visual-lamp", label: "LUMEN / MINI", badge: "محبوب", price: 1890000, rating: "۴.۶", reviews: 15,
      summary: "نورپردازی جمع‌وجور و دلنشین برای میز کار یا اتاق؛ لومن مینی حال‌وهوای فضا را عوض می‌کند.",
      description: "چراغ هوشمند لومن مینی نور کاربردی را در طراحی کوچکی ارائه می‌دهد که روی میز یا کنار تخت به‌راحتی جا می‌گیرد. برای هماهنگی با نیازت، جزئیات اتصال و سازگاری را پیش از خرید بررسی کن.",
      specs: [["نوع محصول", "چراغ هوشمند"], ["کاربری", "نورپردازی فضای داخلی"], ["طراحی", "رومیزی و جمع‌وجور"], ["اتصال", "بر اساس نسخه محصول"]],
      art: '<div class="mini-lamp"><span></span><i></i></div>'
    },
    "keypad-pro": {
      name: "کیبورد مکانیکال کی‌پد پرو", category: "لوازم جانبی", visual: "visual-keyboard", label: "KEYPAD / PRO", badge: "٪ ۱۰ تخفیف", price: 3290000, rating: "۴.۹", reviews: 21,
      summary: "تجربه تایپ دقیق‌تر و خوشایندتر با طراحی مکانیکال؛ مناسب میز کار و ستاپ خانگی.",
      description: "کی‌پد پرو تجربه تایپ را با حس کلیدهای مکانیکال و چیدمان کاربردی ارتقا می‌دهد. ظاهر جمع‌وجور آن فضای میز را آزاد نگه می‌دارد و برای کار روزانه و استفاده خانگی مناسب است.",
      specs: [["نوع کلید", "مکانیکال"], ["کاربری", "کار و استفاده روزمره"], ["طراحی", "جمع‌وجور"], ["رابط اتصال", "بر اساس نسخه محصول"]],
      art: '<div class="mini-keyboard"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>'
    },
    "air-fit": {
      name: "ایربادز بی‌سیم ایر فیت", category: "صوتی و تصویری", visual: "visual-earbuds", label: "AIR / FIT", badge: "پیشنهاد ما", price: 2790000, rating: "۴.۷", reviews: 11,
      summary: "ایربادز سبک و بی‌سیم برای موسیقی و تماس؛ همراهی راحت در رفت‌وآمد و کارهای روزانه.",
      description: "ایر فیت با طراحی جمع‌وجور، گوش‌دادن به موسیقی و پاسخ‌دادن به تماس‌ها را در طول روز راحت‌تر می‌کند. محفظه نگهدارنده کمک می‌کند ایربادزها را مرتب و آماده همراه داشته باشی.",
      specs: [["نوع اتصال", "بی‌سیم بلوتوث"], ["کاربری", "موسیقی و تماس"], ["طراحی", "داخل‌گوشی"], ["اقلام همراه", "محفظه نگهدارنده و کابل شارژ"]],
      art: '<div class="mini-earbuds"><span>♪</span></div>'
    }
  };

  const detailRoot = document.querySelector("[data-product-detail]");

if (detailRoot) {
  const productData = document.querySelector("[data-django-product]");

  if (!productData) {
    console.error("اطلاعات محصول از جنگو در صفحه پیدا نشد.");
  } else {
    const product = {
      id: productData.dataset.id,
      name: productData.dataset.name,
      description: productData.dataset.description,
      image: productData.dataset.image,
      category: productData.dataset.category
    };

    document.title = `${product.name} | دیجینو`;

    document.querySelector('meta[property="og:title"]')
      ?.setAttribute("content", `${product.name} | دیجینو`);

    document.querySelector('meta[name="description"]')
      ?.setAttribute("content", product.description);

    document.querySelector("[data-product-breadcrumb]").textContent =
      product.name;

    document.querySelector("[data-detail-name]").textContent =
      product.name;

    document.querySelector("[data-detail-description]").textContent =
      product.description;

    document.querySelector("[data-detail-long-description]").textContent =
      product.description;

    const categoryElement =
      document.querySelector("[data-detail-category]");

    if (categoryElement) {
      categoryElement.textContent = product.category || "بدون دسته‌بندی";
    }

    const addToCartButton =
      document.querySelector("[data-detail-add-to-cart]");

    if (addToCartButton) {
      addToCartButton.dataset.id = product.id;
      addToCartButton.dataset.name = product.name;
    }

    const visualElement =
      document.querySelector("[data-detail-visual]");

    if (visualElement && product.image) {
      let imageElement = visualElement.querySelector("img");

      if (!imageElement) {
        imageElement = document.createElement("img");
        imageElement.alt = product.name;
        visualElement.replaceChildren(imageElement);
      }

      imageElement.src = product.image;
      imageElement.alt = product.name;
    }
  }
}
  document.querySelectorAll(".product-card").forEach((card) => {
    const id = card.querySelector("[data-add-to-cart]")?.dataset.id;
    if (!id || !productDetails[id]) return;
    const href = `product.html?id=${encodeURIComponent(id)}`;
    const visualLink = card.querySelector(".product-visual");
    if (visualLink) visualLink.href = href;
    const heading = card.querySelector(".product-info h3");
    if (heading && !heading.querySelector("a")) {
      const link = document.createElement("a");
      link.href = href;
      link.textContent = heading.textContent;
      heading.replaceChildren(link);
    } else if (heading?.querySelector("a")) {
      heading.querySelector("a").href = href;
    }
  });

  let detailQuantity = 1;
  document.querySelectorAll("[data-detail-quantity]").forEach((button) => {
    button.addEventListener("click", () => {
      detailQuantity = Math.max(1, detailQuantity + (button.dataset.detailQuantity === "increase" ? 1 : -1));
      document.querySelector("[data-detail-quantity-value]").textContent = digits.format(detailQuantity);
    });
  });
  document.querySelectorAll("[data-detail-tab]").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll("[data-detail-tab]").forEach((item) => {
        const active = item === tab;
        item.classList.toggle("active", active);
        item.setAttribute("aria-selected", String(active));
      });
      document.querySelectorAll("[data-detail-panel]").forEach((panel) => {
        panel.hidden = panel.dataset.detailPanel !== tab.dataset.detailTab;
      });
    });
  });
  document.querySelectorAll(".color-option").forEach((option) => {
    option.addEventListener("click", () => {
      document.querySelectorAll(".color-option").forEach((item) => item.classList.toggle("selected", item === option));
      document.querySelector(".selected-color").textContent = option.title;
      document.querySelector("[data-detail-visual]").dataset.selectedColor = option.title;
    });
  });
  document.querySelector("[data-detail-reviews]")?.addEventListener("click", () => {
    document.querySelector('[data-detail-tab="reviews"]')?.click();
  });

  document.querySelectorAll("[data-add-to-cart]").forEach((button) => {
    button.addEventListener("click", () => {
      const item = {
        id: button.dataset.planId ? `subscription-${button.dataset.planId}-${button.dataset.planTerm || "monthly"}` : button.dataset.id,
        name: button.dataset.name,
        price: Number(button.dataset.price),
        quantity: button.hasAttribute("data-detail-add-to-cart") ? detailQuantity : 1,
        type: button.dataset.itemType
      };
      if (!item.id || !item.name || !Number.isFinite(item.price) || item.price < 0) {
        showToast("اطلاعات این محصول کامل نیست.");
        return;
      }
      const cart = readCart();
      const existing = cart.find((product) => product.id === item.id);
      if (existing) existing.quantity += 1;
      else cart.push(item);
      writeCart(cart);
      updateCartCount(cart);
      const detailFeedback = document.querySelector("[data-detail-feedback]");
      if (button.hasAttribute("data-detail-add-to-cart") && detailFeedback) {
        detailFeedback.textContent = `${digits.format(item.quantity)} عدد ${item.name} به سبد خرید اضافه شد.`;
      }
      showToast(`${item.name} به سبد خرید اضافه شد.`);
    });
  });

  const billingToggle = document.querySelector("[data-billing-toggle]");
  billingToggle?.addEventListener("click", () => {
    const isYearly = billingToggle.getAttribute("aria-checked") !== "true";
    const term = isYearly ? "yearly" : "monthly";
    billingToggle.setAttribute("aria-checked", String(isYearly));
    document.querySelectorAll("[data-billing-label]").forEach((label) => {
      label.classList.toggle("active", label.dataset.billingLabel === term);
    });
    document.querySelectorAll("[data-plan-price]").forEach((price) => {
      const amount = Number(price.dataset[term]);
      price.textContent = digits.format(amount);
    });
    document.querySelectorAll("[data-plan-period]").forEach((period) => {
      period.textContent = isYearly ? "تومان / سال" : "تومان / ماه";
    });
    document.querySelectorAll("[data-plan-buy]").forEach((button) => {
      const plan = button.dataset.planId === "plus" ? "پلاس" : "پرو";
      button.dataset.planTerm = term;
      button.dataset.price = button.dataset[term];
      button.dataset.name = `اشتراک دیجینو ${plan} (${isYearly ? "سالانه" : "ماهانه"})`;
    });
  });

  document.querySelectorAll("[data-auth-tab]").forEach((tab) => {
    tab.addEventListener("click", () => {
      const selectedForm = tab.dataset.authTab;
      document.querySelectorAll("[data-auth-tab]").forEach((item) => {
        const active = item === tab;
        item.classList.toggle("active", active);
        item.setAttribute("aria-selected", String(active));
      });
      document.querySelectorAll("[data-auth-form]").forEach((form) => {
        form.hidden = form.dataset.authForm !== selectedForm;
      });
    });
  });

  document.querySelectorAll("[data-auth-form]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      if (!form.reportValidity()) return;
      const feedback = form.querySelector("[data-auth-feedback]");
      const email = form.elements.email.value.trim();
      try {
        sessionStorage.setItem("digino-verification-email", email);
        sessionStorage.setItem("digino-verification-flow", form.dataset.authForm);
        window.location.assign("verify.html");
      } catch (error) {
        console.error("Unable to start email verification.", error);
        feedback.textContent = "رفتن به مرحله تأیید ممکن نشد؛ تنظیمات ذخیره‌سازی مرورگر را بررسی کن.";
      }
    });
  });

  document.querySelector("[data-forgot-password]")?.addEventListener("click", () => {
    const feedback = document.querySelector('[data-auth-form="login"] [data-auth-feedback]');
    const email = document.querySelector('[data-auth-form="login"] input[name="email"]')?.value.trim();
    if (!feedback) return;
    if (!email) {
      feedback.textContent = "اول ایمیلت را وارد کن.";
      return;
    }
    feedback.textContent = "بازیابی رمز عبور در نسخه‌ی نمایشی به سرور متصل نیست.";
  });

  const verificationForm = document.querySelector("[data-verification-form]");
  if (verificationForm) {
    const emailLabel = document.querySelector("[data-verification-email]");
    const feedback = document.querySelector("[data-verification-feedback]");
    const codeInput = verificationForm.querySelector('input[name="code"]');
    let email = "";
    let flow = "login";
    try {
      email = sessionStorage.getItem("digino-verification-email") || "";
      flow = sessionStorage.getItem("digino-verification-flow") || "login";
    } catch (error) {
      console.error("Unable to read the pending email verification.", error);
      feedback.textContent = "اطلاعات مرحله قبل در دسترس نیست؛ لطفاً دوباره تلاش کن.";
    }
    if (email) {
      emailLabel.textContent = email;
      document.querySelector("[data-verification-title]").textContent = flow === "register"
        ? "حسابت را با ایمیل تأیید کن"
        : "ورودت را با ایمیل تأیید کن";
    } 
    codeInput.addEventListener("input", () => {
      const persianDigits = "۰۱۲۳۴۵۶۷۸۹";
      const arabicDigits = "٠١٢٣٤٥٦٧٨٩";
      codeInput.value = [...codeInput.value].map((character) => {
        const persianIndex = persianDigits.indexOf(character);
        if (persianIndex >= 0) return String(persianIndex);
        const arabicIndex = arabicDigits.indexOf(character);
        return arabicIndex >= 0 ? String(arabicIndex) : character;
      }).join("").replace(/\D/g, "").slice(0, 6);
    });
    verificationForm.addEventListener("submit", (event) => {
      event.preventDefault();
      if (!verificationForm.reportValidity()) return;
      feedback.textContent = "کد وارد شد، اما بررسی آن در نسخه‌ی نمایشی به سرور متصل نیست و تأیید انجام نشد.";
    });
    document.querySelector("[data-resend-code]")?.addEventListener("click", () => {
      feedback.textContent = email
        ? "ارسال دوباره کد در نسخه‌ی نمایشی فعال نیست؛ سرویس ایمیل به سرور متصل نشده است."
        : "ابتدا از صفحه ورود یا ثبت‌نام یک درخواست تأیید بساز.";
    });
  }

  document.querySelector("[data-cart-items]")?.addEventListener("click", (event) => {
    const target = event.target;
    const removeId = target.closest("[data-remove-item]")?.dataset.removeItem;
    const quantityButton = target.closest("[data-quantity]");
    const quantityId = quantityButton?.dataset.id;
    if (!removeId && !quantityId) return;
    let cart = readCart();
    if (removeId) cart = cart.filter((item) => item.id !== removeId);
    if (quantityId && quantityButton) {
      const item = cart.find((product) => product.id === quantityId);
      if (item) {
        item.quantity += quantityButton.dataset.quantity === "increase" ? 1 : -1;
        if (item.quantity <= 0) cart = cart.filter((product) => product.id !== quantityId);
      }
    }
    writeCart(cart);
    renderCart();
  });

  const productGrid = document.querySelector("[data-product-grid]");
  function fuzzyMatch(text, query) {
  text = text.toLocaleLowerCase("fa").trim();
  query = query.toLocaleLowerCase("fa").trim();

  if (text.includes(query)) {
    return true;
  }

  const words = text.split(/\s+/);

  return words.some((word) => {
    if (Math.abs(word.length - query.length) > 1) {
      return false;
    }

    let previous = Array.from(
      { length: query.length + 1 },
      (_, i) => i
    );

    for (let i = 1; i <= word.length; i++) {
      const current = [i];

      for (let j = 1; j <= query.length; j++) {
        const cost = word[i - 1] === query[j - 1] ? 0 : 1;

        current[j] = Math.min(
          current[j - 1] + 1,
          previous[j] + 1,
          previous[j - 1] + cost
        );
      }

      previous = current;
    }

    return previous[query.length] <= 1;
  });
}
  if (productGrid) {
    const cards = [...productGrid.querySelectorAll(".product-card")];
    const search = document.querySelector("[data-product-search]");
    const emptyMessage = document.querySelector("[data-empty-search]");
    const sort = document.querySelector("[data-product-sort]");
    let activeFilter = "all";

    const applyProductFilters = () => {
      const query = (search?.value || "").trim().toLocaleLowerCase("fa");
      let visible = cards.filter((card) => {
        const categoryMatches = activeFilter === "all" || card.dataset.category === activeFilter;
      const searchMatches =!query || fuzzyMatch(card.dataset.search || "", query);
        card.hidden = !(categoryMatches && searchMatches);
        return !card.hidden;
      });
      if (sort?.value === "price-asc" || sort?.value === "price-desc") {
        const direction = sort.value === "price-asc" ? 1 : -1;
        visible.sort((a, b) => {
          const priceA = Number(a.querySelector("[data-price]")?.dataset.price || a.querySelector("[data-add-to-cart]")?.dataset.price || 0);
          const priceB = Number(b.querySelector("[data-price]")?.dataset.price || b.querySelector("[data-add-to-cart]")?.dataset.price || 0);
          return (priceA - priceB) * direction;
        });
        visible.forEach((card) => productGrid.append(card));
      }
      if (emptyMessage) emptyMessage.hidden = visible.length > 0;
    };

    document.querySelectorAll("[data-filter]").forEach((button) => {
      button.addEventListener("click", () => {
        activeFilter = button.dataset.filter;
        document.querySelectorAll("[data-filter]").forEach((filter) => filter.classList.toggle("active", filter === button));
        applyProductFilters();
      });
    });
    search?.addEventListener("input", applyProductFilters);
    sort?.addEventListener("change", applyProductFilters);
    const requestedCategory = new URLSearchParams(window.location.search).get("category");
    if (requestedCategory && [...document.querySelectorAll("[data-filter]")].some((button) => button.dataset.filter === requestedCategory)) {
      activeFilter = requestedCategory;
      document.querySelector(`[data-filter="${requestedCategory}"]`)?.classList.add("active");
      document.querySelector('[data-filter="all"]')?.classList.remove("active");
    }
    applyProductFilters();
  }

  document.querySelector("[data-copy-code]")?.addEventListener("click", async (event) => {
    try {
      await navigator.clipboard.writeText("HELLO10");
      event.currentTarget.textContent = "کپی شد ✓";
      showToast("کد تخفیف HELLO10 کپی شد.");
    } catch (error) {
      console.error("Unable to copy the discount code.", error);
      showToast("کپی خودکار ممکن نشد؛ کد HELLO10 را دستی وارد کن.");
    }
  });

  document.querySelector("[data-contact-form]")?.addEventListener("submit", (event) => {
    event.preventDefault();
    const feedback = document.querySelector("[data-form-feedback]");
    if (!event.currentTarget.reportValidity()) return;
    feedback.textContent = "این فرم در نسخه‌ی نمایشی به سرور متصل نیست و پیامت ارسال نشد.";
    event.currentTarget.reset();
  });

  document.querySelector(".newsletter-form")?.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!event.currentTarget.reportValidity()) return;
    event.currentTarget.reset();
    showToast("عضویت خبرنامه در نسخه‌ی نمایشی به سرور متصل نیست.");
  });

  document.querySelector("[data-checkout]")?.addEventListener("click", () => {
    if (!readCart().length) showToast("سبد خریدت خالیه. اول یک محصول انتخاب کن.");
    else showToast("اتصال به درگاه پرداخت در نسخه نمایشی فعال نیست.");
  });
})();
