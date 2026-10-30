// app/static/js/i18n.js
window.currentLang = 'fa';

const translations = {
    fa: {
        title: "ForestPulse-3D",
        subtitle: "جنگل‌های کهنسال هیرکانی | سامانه پایش لیدار ماهواره‌ای GEDI و ICESat-2",
        mode_adv: "پیشرفته",
        mode_field: "صحرایی",
        btn_transect: "ابزار ترانسکت",
        fire_title: "تحلیل سوخت زیرین و نردبان حریق",
        fuel_ratio: "نسبت نردبان سوخت",
        understory_cover: "پوشش اشکوب زیرین",
        canopy_height: "میانگین ارتفاع تاج (RH100)",
        canopy_cover: "پوشش تاج درختان",
        agbd_title: "زیست‌توده روی‌زمینی (AGBD) & کربن",
        carbon_stock: "ذخیره کربن زیستی:",
        co2_seq: "معادل جذب کربن دی‌اکسید:",
        fhd_title: "شاخص تنوع ارتفاعی (FHD)",
        vcp_title: "پروفایل عمودی تاج پوشش (VCP)",
        transect_box_title: "پروفایل مقطع عرضی عوارض و اشکوب درختان (Transect Profile)",
        transect_box_desc: "روی نقشه دو نقطه دلخواه کلیک کنید تا مقطع بین آن‌ها آنالیز شود.",
        lang_btn: "English"
    },
    en: {
        title: "ForestPulse-3D",
        subtitle: "Hyrcanian Ancient Forests | GEDI & ICESat-2 Satellite LiDAR System",
        mode_adv: "Advanced",
        mode_field: "Field",
        btn_transect: "Transect Tool",
        fire_title: "Understory Fuel & Fire Ladder Analysis",
        fuel_ratio: "Fuel Ladder Ratio",
        understory_cover: "Understory Cover",
        canopy_height: "Mean Canopy Height (RH100)",
        canopy_cover: "Canopy Cover",
        agbd_title: "Aboveground Biomass (AGBD) & Carbon",
        carbon_stock: "Carbon Stock:",
        co2_seq: "CO₂ Equivalent:",
        fhd_title: "Foliage Height Diversity (FHD)",
        vcp_title: "Vertical Canopy Profile (VCP)",
        transect_box_title: "Canopy & DEM Cross-Section Transect Profile",
        transect_box_desc: "Click two points on the map to analyze the profile between them.",
        lang_btn: "فارسی"
    }
};

window.setLanguage = function(lang) {
    window.currentLang = lang;
    const t = translations[lang] || translations.fa;
    document.documentElement.dir = (lang === 'fa') ? 'rtl' : 'ltr';
    document.documentElement.lang = lang;

    const safeSet = (id, text) => {
        const el = document.getElementById(id);
        if (el) el.innerText = text;
    };

    safeSet('lbl-app-title', t.title);
    safeSet('header-subtitle', t.subtitle);
    safeSet('btn-mode-adv', t.mode_adv);
    safeSet('btn-mode-field', t.mode_field);
    safeSet('lbl-btn-transect', t.btn_transect);
    safeSet('lbl-fire-title', t.fire_title);
    safeSet('lbl-fuel-ratio', t.fuel_ratio);
    safeSet('lbl-understory-cover', t.understory_cover);
    safeSet('lbl-canopy-height', t.canopy_height);
    safeSet('lbl-canopy-cover', t.canopy_cover);
    safeSet('lbl-agbd-title', t.agbd_title);
    safeSet('lbl-carbon-stock', t.carbon_stock);
    safeSet('lbl-co2-seq', t.co2_seq);
    safeSet('lbl-fhd-title', t.fhd_title);
    safeSet('lbl-vcp-title', t.vcp_title);
    safeSet('lbl-transect-title', t.transect_box_title);
    safeSet('lbl-transect-desc', t.transect_box_desc);

    const langBtn = document.getElementById('lang-switch-btn');
    if (langBtn) langBtn.innerText = t.lang_btn;

    // Refresh charts and data text safely if available
    const select = document.getElementById('hotspot-select');
    if (select && typeof window.loadHotspotData === 'function') {
        window.loadHotspotData(select.value);
    }
};
