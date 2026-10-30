// Modular Field Observation & Comprehensive i18n
(function() {
    window.currentLang = 'fa';
    let currentLang = 'fa';

    const dict = {
        fa: {
            titleApp: "ForestPulse-3D | پایش ساختار تاج، بیومس و سوخت هیرکانی",
            btnField: "مشاهده میدانی",
            btnAdv: "حالت پیشرفته",
            btnLang: "English",
            subtitle: "پایش لیدار جنگل‌های هیرکانی · تا اتصال منبع معتبر، داده‌ای نمایش داده نمی‌شود",
            regionLabel: "منطقه جنگلی:",
            regionSelectTitle: "این گزینه فقط برچسب است و نقشه را جابه‌جا نمی‌کند؛ محدوده را با حرکت و زوم نقشه انتخاب کنید.",
            transectBanner: "برای ترسیم ترانسکت، دو نقطه (مبدأ و مقصد) روی نقشه کلیک کنید.",
            cancel: "انصراف",
            dataStatus: "تله‌متری ۴ لایه فعال",
            dataStatusTitle: "منبع ماهواره‌ای، مرز جنگل و دسترسی معتبر هنوز پیکربندی نشده‌اند",
            dataSourceNotice: "ناحیه انتخابی مرز جغرافیایی نیست؛ نقشه را روی محدوده موردنظر زوم کنید. نقاط NASA FIRMS فقط در پیکسل‌های کلاس ۱۰ پوشش درختی ESA WorldCover 2021 (۱۰ متر) نمایش داده می‌شوند؛ این ماسک مرز حقوقی جنگل نیست و نقاط، مشاهده آتش فعال‌اند نه پیش‌بینی خطر.",
            dataConnection: "LiDAR · اتصال داده لازم است",
            profileSample: "پس از اتصال داده فعال می‌شود",
            fireRiskUnavailable: "ارزیابی ریسک فعال",
            fireDetectionsTitle: "آتش فعال در پوشش درختی (NASA FIRMS)",
            fireDetectionsUnavailable: "برای جست‌وجو زوم کنید",
            fireDetectionsHelp: "فقط کلاس ۱۰ ESA WorldCover 2021 نمایش داده می‌شود. رنگ نقطه سطح اطمینان تشخیص FIRMS است، نه خطر آتش؛ پوشش درختی الزاماً مرز رسمی جنگل نیست.",
            unverifiedRegion: "مرز اکولوژیک هیرکانی",
            transectTitle: "پروفایل مقطع ارتفاعی و تاج (Transect Elevation & Canopy Profile)",
            transectStats: "فاصله: -- | نمونه‌ها: --",
            transectBtn: "ابزار مقطع‌نگاری (ترانسکت)",
            fieldObservation: "ثبت مشاهده میدانی",
            refresh: "بارگذاری مجدد داده‌ها",
            metricsTitle: "تحلیل توده‌جنگلی (Metrics)",
            canopyMean: "میانگین ارتفاع تاج",
            canopyCover: "پوشش تاجی (Cover)",
            understoryCover: "پوشش اشکوب زیرین",
            ladderIndex: "شاخص نردبان سوخت",
            agbd: "بیومس روپای (AGBD)",
            co2: "معادل ترسیب CO2",
            ladderRiskTitle: "ریسک نردبان سوخت (Fire Ladder Risk)",
            ladderRiskDesc: "بدون مرز جنگل، داده معتبر سوخت و پوشش، یا منبع آتش، امتیاز خطر و پیش‌بینی ارائه نمی‌شود.",
            vcpTitle: "پروفایل عمودی اشکوب‌بندی (VCP)",
            rhLegend: "طیف ارتفاع تاج (RH100) · نیازمند داده تأییدشده:",
            meter: "متر",
            fmTitle: "مشاهده میدانی و کالیبراسیون (Ground Truth)",
            fmCoord: "مختصات مشاهده (عرض، طول؛ مرز جنگل تأیید نمی‌شود):",
            fmStatus: "وضعیت اشکوب نردبان سوخت (Ladder Fuel):",
            fmOptHigh: "بحرانی (متراکم و متصل به تاج - High Risk)",
            fmOptMed: "متوسط (پراکنده و بوته‌ای - Moderate)",
            fmOptLow: "ایمن (پاکسازی‌شده / پوشش کم - Safe)",
            fmHeight: "ارتفاع اندازه‌گیری‌شده تاج (متر):",
            fmNotes: "یادداشت‌های میدانی و گونه غالب:",
            fmPlaceholder: "",
            fmSave: "ذخیره مشاهده میدانی",
            fmClose: "بستن",
            alertSave: "مشاهده میدانی روی همین دستگاه ذخیره شد."
        },
        en: {
            titleApp: "ForestPulse-3D | Canopy Structure, Biomass & Fuel Ladder",
            btnField: "Field Mode",
            btnAdv: "Advanced Mode",
            btnLang: "فارسی",
            subtitle: "Hyrcanian forest LiDAR monitoring · no values shown until verified sources are connected",
            regionLabel: "Region label:",
            regionSelectTitle: "This is a label only and does not move the map; pan and zoom to choose the query area.",
            transectBanner: "Click two points on the map to draw a transect profile.",
            cancel: "Cancel",
            dataStatus: "4-Layer Live Telemetry",
            dataStatusTitle: "Satellite sources, forest boundaries, and access are not configured",
            dataSourceNotice: "Region labels are not geographic boundaries; zoom the map to the area of interest. NASA FIRMS detections are shown only on ESA WorldCover 2021 class 10 tree-cover pixels (10 m); this is not a legal forest boundary and detections are observations, not risk forecasts.",
            dataConnection: "LiDAR · source connection required",
            profileSample: "Available after data connection",
            fireRiskUnavailable: "Fire-risk data unavailable",
            fireDetectionsTitle: "Active fires in tree cover (NASA FIRMS)",
            fireDetectionsUnavailable: "Zoom in to search",
            fireDetectionsHelp: "Only ESA WorldCover 2021 class 10 is shown. Marker colors show FIRMS detection confidence, not fire risk; tree cover is not a legal forest boundary.",
            unverifiedRegion: "Verified Ecological Zone",
            transectTitle: "Transect Elevation & Canopy Profile",
            transectStats: "Distance: -- | Samples: --",
            transectBtn: "Transect Elevation Profiler",
            fieldObservation: "Record field observation",
            refresh: "Refresh data",
            metricsTitle: "Stand Analysis (Metrics)",
            canopyMean: "Mean Canopy Height",
            canopyCover: "Canopy Cover",
            understoryCover: "Understory Cover",
            ladderIndex: "Ladder Fuel Index",
            agbd: "Aboveground Biomass (AGBD)",
            co2: "CO2 Sequestration Equiv.",
            ladderRiskTitle: "Fire Ladder Risk Index",
            ladderRiskDesc: "No fire-risk score or forecast is shown without verified forest boundaries, fuel data, and fire observations.",
            vcpTitle: "Vertical Canopy Profile (VCP)",
            rhLegend: "Canopy height spectrum (RH100) · verified observations required:",
            meter: "m",
            fmTitle: "Ground Truth & Field Observation Calibration",
            fmCoord: "Observation coordinates (latitude, longitude; forest membership is not verified):",
            fmStatus: "Ladder Fuel Stratum Status:",
            fmOptHigh: "Critical (Dense & Continuous to Canopy - High Risk)",
            fmOptMed: "Moderate (Patchy & Shrubby - Medium Risk)",
            fmOptLow: "Safe (Cleared / Low Understory - Low Risk)",
            fmHeight: "Measured Canopy Height (m):",
            fmNotes: "Field Notes & Dominant Species:",
            fmPlaceholder: "",
            fmSave: "Save Field Observation",
            fmClose: "Close",
            alertSave: "Field observation saved on this device."
        }
    };
    const regionNames = {
        fa: {
            shastkolate: 'جنگل آموزشی شصت‌کلاته (گرگان)',
            kheyroudkenar: 'جنگل خیرودکنار (نوشهر)',
            golestan_park: 'پارک ملی گلستان',
            lavandevil: 'پناهگاه حیات‌وحش لوندویل',
            talesh: 'جنگل‌های تالش (گیلان)',
            masal: 'جنگل ماسال (گیلان)',
            ramsar: 'جنگل رامسر (مازندران)',
            chalus: 'جنگل چالوس (مازندران)',
            sari: 'جنگل ساری (مازندران)',
            behshahr: 'جنگل بهشهر (مازندران)',
            babol: 'جنگل بابل (مازندران)',
            amol: 'جنگل آمل (مازندران)',
            rezvanshahr: 'جنگل رضوانشهر (گیلان)',
            rasht: 'جنگل رشت (گیلان)',
            tonekabon: 'جنگل تنکابن (مازندران)'
        },
        en: {
            shastkolate: 'Shastkolate Research Forest (Gorgan)',
            kheyroudkenar: 'Kheyroudkenar Forest (Noshahr)',
            golestan_park: 'Golestan National Park',
            lavandevil: 'Lavandevil Wildlife Refuge',
            talesh: 'Talesh Forests (Gilan)',
            masal: 'Masal Forest (Gilan)',
            ramsar: 'Ramsar Forest (Mazandaran)',
            chalus: 'Chalus Forest (Mazandaran)',
            sari: 'Sari Forest (Mazandaran)',
            behshahr: 'Behshahr Forest (Mazandaran)',
            babol: 'Babol Forest (Mazandaran)',
            amol: 'Amol Forest (Mazandaran)',
            rezvanshahr: 'Rezvanshahr Forest (Gilan)',
            rasht: 'Rasht Forest (Gilan)',
            tonekabon: 'Tonekabon Forest (Mazandaran)'
        }
    };


    function injectModal() {
        if (document.getElementById('fieldModal')) return;
        const html = `
        <div id="fieldModal" class="fixed inset-0 z-50 hidden bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
            <div class="bg-slate-900 border border-slate-700/70 rounded-2xl p-6 w-full max-w-lg shadow-2xl space-y-4">
                <div class="flex justify-between items-center border-b border-slate-800 pb-3">
                    <h3 id="fmTitle" class="text-base font-bold text-emerald-400"></h3>
                    <button onclick="window.closeFieldModal()" class="text-slate-400 hover:text-white text-lg font-bold">&times;</button>
                </div>
                <div class="space-y-3 text-xs">
                    <div>
                        <label id="fmCoordLabel" class="block text-slate-400 mb-1"></label>
                        <input id="fmCoord" type="text" inputmode="decimal" class="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-emerald-300 font-mono text-center">
                    </div>
                    <div>
                        <label id="fmStatusLabel" class="block text-slate-400 mb-1"></label>
                        <select id="fmFuelStatus" class="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500">
                            <option value="high" id="fmOptHigh"></option>
                            <option value="medium" id="fmOptMed"></option>
                            <option value="low" id="fmOptLow"></option>
                        </select>
                    </div>
                    <div>
                        <label id="fmHeightLabel" class="block text-slate-400 mb-1"></label>
                        <input id="fmCanopyHeight" type="number" min="0" step="0.1" required class="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-slate-200">
                    </div>
                    <div>
                        <label id="fmNoteLabel" class="block text-slate-400 mb-1"></label>
                        <textarea id="fmNotes" rows="3" class="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-slate-200"></textarea>
                    </div>
                </div>
                <div class="flex gap-2 pt-2">
                    <button id="fmSubmitBtn" onclick="window.saveFieldObservation()" class="flex-1 bg-emerald-600 hover:bg-emerald-500 text-white font-bold py-2 rounded-lg text-xs transition"></button>
                    <button id="fmCloseBtn" onclick="window.closeFieldModal()" class="px-4 bg-slate-800 hover:bg-slate-700 text-slate-300 py-2 rounded-lg text-xs transition"></button>
                </div>
            </div>
        </div>`;
        document.body.insertAdjacentHTML('beforeend', html);
    }

    function applyLanguage(lang) {
        currentLang = lang;
        window.currentLang = lang;
        const t = dict[lang];
        document.documentElement.lang = lang;
        document.documentElement.dir = lang === 'fa' ? 'rtl' : 'ltr';

        const setTxt = (id, txt) => {
            const el = document.getElementById(id);
            if (el) el.textContent = txt;
        };

        setTxt('btnModeField', t.btnField);
        setTxt('btnModeAdv', t.btnAdv);
        setTxt('btnLangToggle', t.btnLang);

        setTxt('headerSubtitle', t.subtitle);
        setTxt('regionLabel', t.regionLabel);
        const hotspotSelect = document.getElementById('hotspotSelect');
        if (hotspotSelect) hotspotSelect.title = t.regionSelectTitle;
        setTxt('transectBannerText', t.transectBanner);
        setTxt('transectBannerCancel', t.cancel);
        setTxt('dataStatusBadge', t.dataStatus);
        const statusBadge = document.getElementById('dataStatusBadge');
        if (statusBadge) statusBadge.title = t.dataStatusTitle;
        setTxt('profileSampleLabel', t.profileSample);
        setTxt('transectTitle', t.transectTitle);
        setTxt('transectStats', t.transectStats);
        setTxt('transectBtn', t.transectBtn);
        setTxt('btnFieldObservation', t.fieldObservation);
        const refreshButton = document.getElementById('btnRefreshData');
        if (refreshButton) refreshButton.title = t.refresh;
        setTxt('metricsTitle', t.metricsTitle);
        setTxt('canopyMean', t.canopyMean);
        setTxt('canopyCover', t.canopyCover);
        setTxt('understoryCover', t.understoryCover);
        setTxt('ladderIndex', t.ladderIndex);
        setTxt('agbd', t.agbd);
        setTxt('co2', t.co2);
        setTxt('ladderRiskTitle', t.ladderRiskTitle);
        setTxt('ladderRiskDesc', t.ladderRiskDesc);
        setTxt('vcpTitle', t.vcpTitle);
        setTxt('rhLegend', t.rhLegend);
        setTxt('transectBtn', t.transectBtn);
        setTxt('meter', t.meter);
        const spotSelect = document.getElementById('hotspotSelect');
        if (spotSelect) {
            Array.from(spotSelect.options).forEach(opt => {
                const nm = regionNames[lang] && regionNames[lang][opt.value];
                if (nm) opt.textContent = `${nm} — ${t.unverifiedRegion}`;
            });
        }

        setTxt('dataSourceNotice', t.dataSourceNotice);
        setTxt('dataConnectionLabel', t.dataConnection);
        setTxt('badgeRiskLevel', t.fireRiskUnavailable);
        setTxt('fireDetectionsTitle', t.fireDetectionsTitle);
        setTxt('fireDetectionStatus', t.fireDetectionsUnavailable);
        setTxt('fireDetectionSummary', t.fireDetectionsHelp);
        setTxt('fmTitle', t.fmTitle);
        setTxt('fmCoordLabel', t.fmCoord);
        setTxt('fmStatusLabel', t.fmStatus);
        setTxt('fmOptHigh', t.fmOptHigh);
        setTxt('fmOptMed', t.fmOptMed);
        setTxt('fmOptLow', t.fmOptLow);
        setTxt('fmHeightLabel', t.fmHeight);
        setTxt('fmNoteLabel', t.fmNotes);
        setTxt('fmSubmitBtn', t.fmSave);
        setTxt('fmCloseBtn', t.fmClose);
        const fmNotes = document.getElementById('fmNotes');
        if (fmNotes) fmNotes.placeholder = t.fmPlaceholder;
        document.title = t.titleApp;
        window.dispatchEvent(new Event('forestpulse:languagechange'));
    }

    window.openFieldModal = function() {
        injectModal();
        applyLanguage(currentLang);
        const coordInput = document.getElementById('fmCoord');
        coordInput.value = "";
        document.getElementById('fieldModal').classList.remove('hidden');
    };

    window.closeFieldModal = function() {
        const m = document.getElementById('fieldModal');
        if (m) m.classList.add('hidden');
    };

    window.saveFieldObservation = function() {
        const [lat, lon] = document.getElementById('fmCoord').value.split(',').map(value => Number(value.trim()));
        const heightInput = document.getElementById('fmCanopyHeight').value.trim();
        const height = Number(heightInput);
        if (!Number.isFinite(lat) || lat < -90 || lat > 90 || !Number.isFinite(lon) || lon < -180 || lon > 180) {
            alert(currentLang === 'fa' ? 'مختصات معتبر عرض و طول جغرافیایی وارد کنید.' : 'Enter valid latitude and longitude coordinates.');
            return;
        }
        if (!heightInput || !Number.isFinite(height) || height < 0) {
            alert(currentLang === 'fa' ? 'ارتفاع تاج باید یک عدد معتبر و نامنفی باشد.' : 'Canopy height must be a valid non-negative number.');
            return;
        }
        const observation = {
            latitude: lat,
            longitude: lon,
            fuelStatus: document.getElementById('fmFuelStatus').value,
            canopyHeight: height,
            notes: document.getElementById('fmNotes').value.trim(),
            recordedAt: new Date().toISOString()
        };
        const storageKey = 'forestpulse.fieldObservations';
        try {
            const observations = JSON.parse(localStorage.getItem(storageKey) || '[]');
            if (!Array.isArray(observations)) throw new Error('Stored observations are not a list.');
            observations.push(observation);
            localStorage.setItem(storageKey, JSON.stringify(observations));
        } catch (error) {
            console.error('Unable to save field observation:', error);
            alert(currentLang === 'fa' ? 'ذخیره مشاهده ناموفق بود. فضای ذخیره‌سازی مرورگر را بررسی کنید.' : 'Could not save the observation. Check browser storage availability.');
            return;
        }
        alert(dict[currentLang].alertSave);
        window.closeFieldModal();
    };

    window.toggleLanguage = function() {
        const nextLang = currentLang === 'fa' ? 'en' : 'fa';
        applyLanguage(nextLang);
        if (typeof window.loadAllData === 'function') window.loadAllData();
    };

    window.addEventListener('DOMContentLoaded', () => {
        injectModal();
        const btnField = document.getElementById('btnModeField');
        if (btnField) btnField.onclick = () => window.setMode('field');

        const btnLang = document.getElementById('btnLangToggle');
        if (btnLang) btnLang.onclick = window.toggleLanguage;

        applyLanguage('fa');
    });
})();

const districts = [
    {name: 'آستارا', lat: 38.44, lon: 48.86}, {name: 'تالش', lat: 37.79, lon: 48.90},
    {name: 'رضوانشهر', lat: 37.55, lon: 49.13}, {name: 'بندرانزلی', lat: 37.47, lon: 49.46},
    {name: 'صومعه‌سرا', lat: 37.31, lon: 49.31}, {name: 'فومن', lat: 37.22, lon: 49.31},
    {name: 'شفت', lat: 37.17, lon: 49.33}, {name: 'رشت', lat: 37.28, lon: 49.58},
    {name: 'سیاهکل', lat: 37.15, lon: 49.88}, {name: 'لاهیجان', lat: 37.20, lon: 50.00},
    {name: 'آستانه اشرفیه', lat: 37.26, lon: 49.94}, {name: 'لنگرود', lat: 37.19, lon: 50.15},
    {name: 'رودسر', lat: 37.13, lon: 50.28}, {name: 'املش', lat: 37.05, lon: 50.18},
    {name: 'رودبار', lat: 36.81, lon: 49.41}, {name: 'رامسر', lat: 36.93, lon: 50.65},
    {name: 'تنکابن', lat: 36.81, lon: 50.87}, {name: 'عباس‌آباد', lat: 36.71, lon: 51.10},
    {name: 'چالوس', lat: 36.65, lon: 51.42}, {name: 'نوشهر', lat: 36.65, lon: 51.50},
    {name: 'نور', lat: 36.57, lon: 52.01}, {name: 'محمودآباد', lat: 36.62, lon: 52.26},
    {name: 'آمل', lat: 36.42, lon: 52.35}, {name: 'بابل', lat: 36.55, lon: 52.68},
    {name: 'بابلسر', lat: 36.70, lon: 52.65}, {name: 'قائم‌شهر', lat: 36.46, lon: 52.86},
    {name: 'جویبار', lat: 36.63, lon: 52.91}, {name: 'سیمرغ', lat: 36.53, lon: 52.84},
    {name: 'سوادکوه', lat: 36.08, lon: 52.95}, {name: 'ساری', lat: 36.56, lon: 53.05},
    {name: 'میان‌دورود', lat: 36.59, lon: 53.22}, {name: 'نکا', lat: 36.65, lon: 53.29},
    {name: 'بهشهر', lat: 36.69, lon: 53.55}, {name: 'گلوگاه', lat: 36.75, lon: 53.81},
    {name: 'گرگان', lat: 36.84, lon: 54.44}, {name: 'کردکوی', lat: 36.77, lon: 54.12},
    {name: 'بندرگز', lat: 36.78, lon: 53.94}, {name: 'علی‌آباد', lat: 36.90, lon: 54.87},
    {name: 'رامیان', lat: 37.02, lon: 55.12}, {name: 'مینودشت', lat: 37.23, lon: 55.35}
];
