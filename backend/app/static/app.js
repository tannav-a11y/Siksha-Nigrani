/**
 * Shiksha Nigrani (शिक्षा निगरानी)
 * Master Client-Side Application Engine
 */

let currentView = 'home';
let authToken = localStorage.getItem('sn_token');
let currentUser = JSON.parse(localStorage.getItem('sn_user') || 'null');

document.addEventListener('DOMContentLoaded', () => {
  updateAuthHeader();
  const urlParams = new URLSearchParams(window.location.search);
  const viewParam = urlParams.get('view') || 'home';
  navigateTo(viewParam);
  lucide.createIcons();
});

function showAlert(message, type = 'info') {
  const container = document.getElementById('systemAlertContainer');
  const alertColors = {
    info: 'bg-blue-50 text-blue-800 border-blue-200',
    success: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    warning: 'bg-amber-50 text-amber-800 border-amber-200',
    error: 'bg-rose-50 text-rose-800 border-rose-200'
  };

  container.innerHTML = `
    <div class="p-3 mb-3 rounded-lg border text-xs flex justify-between items-center ${alertColors[type] || alertColors.info} shadow-sm animate-fade-in">
      <div class="flex items-center gap-2">
        <i data-lucide="${type === 'success' ? 'check-circle' : type === 'error' ? 'alert-octagon' : 'info'}" class="w-4 h-4"></i>
        <span>${message}</span>
      </div>
      <button onclick="this.parentElement.remove()" class="text-slate-500 hover:text-slate-800 font-bold">&times;</button>
    </div>
  `;
  lucide.createIcons();
  setTimeout(() => {
    if (container.firstElementChild) container.firstElementChild.remove();
  }, 6000);
}

function updateAuthHeader() {
  const container = document.getElementById('authHeaderContainer');
  if (currentUser && authToken) {
    container.innerHTML = `
      <div class="flex items-center gap-2">
        <span class="text-xs text-slate-300 font-medium">Hello, <strong>${currentUser.full_name || 'Citizen'}</strong></span>
        <button onclick="handleLogout()" class="px-3 py-1 text-xs font-semibold rounded bg-navy-800 text-slate-300 hover:text-white border border-slate-700 transition">
          Logout
        </button>
      </div>
    `;
  } else {
    container.innerHTML = `
      <button onclick="openLoginModal()" class="px-4 py-1.5 text-xs font-semibold rounded bg-white text-navy-900 hover:bg-slate-100 transition shadow-sm">
        Citizen Sign In
      </button>
    `;
  }
}

function handleLogout() {
  localStorage.removeItem('sn_token');
  localStorage.removeItem('sn_user');
  authToken = null;
  currentUser = null;
  updateAuthHeader();
  showAlert('Signed out successfully.', 'info');
  navigateTo('home');
}

function navigateTo(viewName) {
  currentView = viewName;
  document.querySelectorAll('.nav-btn').forEach(btn => {
    if (btn.dataset.view === viewName) {
      btn.classList.add('text-white', 'bg-navy-800');
      btn.classList.remove('text-slate-300');
    } else {
      btn.classList.remove('text-white', 'bg-navy-800');
      btn.classList.add('text-slate-300');
    }
  });

  const app = document.getElementById('appContainer');
  window.scrollTo({ top: 0, behavior: 'smooth' });

  switch (viewName) {
    case 'home':
      renderHome(app);
      break;
    case 'schools':
      renderSchools(app);
      break;
    case 'report':
      renderReportIssue(app);
      break;
    case 'track':
      renderTrackIssue(app);
      break;
    case 'accountability':
      renderAccountability(app);
      break;
    case 'representatives':
      renderRepresentatives(app);
      break;
    case 'polls':
      renderPolls(app);
      break;
    case 'volunteer':
      renderVolunteer(app);
      break;
    case 'finance':
      renderFinance(app);
      break;
    case 'about':
      renderAbout(app);
      break;
    case 'admin':
      renderAdmin(app);
      break;
    default:
      renderHome(app);
  }
  lucide.createIcons();
}

function toggleMobileMenu() {
  const drawer = document.getElementById('mobileDrawer');
  drawer.classList.toggle('hidden');
}

// ----------------------------------------------------
// 1. HOME VIEW
// ----------------------------------------------------
async function renderHome(container) {
  container.innerHTML = `
    <!-- Hero Section -->
    <section class="bg-navy-900 text-white py-14 px-4 sm:px-6 lg:px-8 border-b border-navy-800">
      <div class="max-w-5xl mx-auto text-center space-y-5">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 text-slate-200 text-xs font-semibold uppercase tracking-wider border border-white/15">
          <span class="w-2 h-2 rounded-full bg-emerald-400"></span> Patna Pilot Phase
        </div>
        <h1 class="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight">
          Public Services Deserve <span class="text-emerald-400">Public Accountability.</span>
        </h1>
        <p class="text-base sm:text-lg text-slate-300 max-w-3xl mx-auto leading-relaxed">
          Discover official public school data, report verified ground infrastructure deficits, track statutory representations, and independently verify real improvements.
        </p>
        <div class="flex flex-wrap justify-center gap-3 pt-3">
          <button onclick="navigateTo('schools')" class="px-6 py-3 rounded-lg bg-emerald-600 hover:bg-emerald-500 font-semibold text-sm transition shadow-lg flex items-center gap-2">
            <i data-lucide="search" class="w-4 h-4"></i> Explore Schools
          </button>
          <button onclick="navigateTo('report')" class="px-6 py-3 rounded-lg bg-white text-navy-900 hover:bg-slate-100 font-semibold text-sm transition shadow-lg flex items-center gap-2">
            <i data-lucide="flag" class="w-4 h-4"></i> Report an Issue
          </button>
          <button onclick="navigateTo('accountability')" class="px-6 py-3 rounded-lg bg-navy-800 hover:bg-navy-700 text-slate-200 border border-slate-700 font-semibold text-sm transition flex items-center gap-2">
            <i data-lucide="bar-chart-3" class="w-4 h-4"></i> Accountability Dashboard
          </button>
        </div>
      </div>
    </section>

    <!-- Real Database-Derived Statistics -->
    <section class="max-w-7xl mx-auto px-4 -mt-8 relative z-20">
      <div id="homeMetricsGrid" class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 text-center animate-pulse">
          <div class="h-8 bg-slate-200 rounded w-1/2 mx-auto mb-2"></div>
          <div class="h-3 bg-slate-100 rounded w-3/4 mx-auto"></div>
        </div>
      </div>
    </section>

    <!-- How It Works Flow -->
    <section class="max-w-7xl mx-auto px-4 py-16">
      <div class="text-center mb-10">
        <h2 class="text-2xl font-bold text-slate-900">How Shiksha Nigrani Operates</h2>
        <p class="text-sm text-slate-500 mt-1 max-w-2xl mx-auto">
          An institutional, evidence-based accountability methodology designed for enduring civic credibility.
        </p>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-4 gap-6 text-center">
        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm relative">
          <div class="w-12 h-12 bg-blue-50 text-blue-700 rounded-xl flex items-center justify-center mx-auto mb-4 font-bold text-lg">1</div>
          <h3 class="font-bold text-slate-900 text-base mb-1">Citizen Reporting</h3>
          <p class="text-xs text-slate-500 leading-relaxed">
            Citizens document school deficits with photo or video evidence. Raw submissions remain securely sealed in a private vault.
          </p>
        </div>

        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm relative">
          <div class="w-12 h-12 bg-amber-50 text-amber-700 rounded-xl flex items-center justify-center mx-auto mb-4 font-bold text-lg">2</div>
          <h3 class="font-bold text-slate-900 text-base mb-1">Evidence Verification</h3>
          <p class="text-xs text-slate-500 leading-relaxed">
            Human reviewers assess UDISE match, sanitize EXIF data, mask child faces, and enforce strict conflict-of-interest firewalls.
          </p>
        </div>

        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm relative">
          <div class="w-12 h-12 bg-indigo-50 text-indigo-700 rounded-xl flex items-center justify-center mx-auto mb-4 font-bold text-lg">3</div>
          <h3 class="font-bold text-slate-900 text-base mb-1">Formal Representation</h3>
          <p class="text-xs text-slate-500 leading-relaxed">
            We map the statutory office (DEO/BEO), generate formal representations, and log Bihar Sahyog grievance reference numbers.
          </p>
        </div>

        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm relative">
          <div class="w-12 h-12 bg-emerald-50 text-emerald-700 rounded-xl flex items-center justify-center mx-auto mb-4 font-bold text-lg">4</div>
          <h3 class="font-bold text-slate-900 text-base mb-1">Independent Resolution</h3>
          <p class="text-xs text-slate-500 leading-relaxed">
            No report is marked resolved merely because an official asserts it. Jan Sahayak volunteers physically verify ground resolution.
          </p>
        </div>
      </div>
    </section>

    <!-- Funding Transparency Meter -->
    <section class="max-w-7xl mx-auto px-4 pb-14">
      <div id="homeFundingCard" class="bg-gradient-to-r from-navy-900 to-navy-800 text-white p-8 rounded-2xl shadow-xl">
        <!-- Rendered dynamically -->
      </div>
    </section>

    <!-- Recent Reviewed Activity -->
    <section class="max-w-7xl mx-auto px-4 pb-16">
      <div class="flex justify-between items-center mb-6">
        <div>
          <h2 class="text-xl font-bold text-slate-900">Recent Public Activity</h2>
          <p class="text-xs text-slate-500">Live feed of verified ground transitions and authority representations.</p>
        </div>
        <button onclick="navigateTo('accountability')" class="text-xs font-semibold text-navy-900 hover:underline">View All &rarr;</button>
      </div>

      <div id="homeRecentActivityList" class="space-y-3">
        <!-- Rendered dynamically -->
      </div>
    </section>
  `;

  // Fetch live stats from API
  try {
    const metricsRes = await fetch('/api/v1/analytics/metrics');
    const m = await metricsRes.json();
    document.getElementById('homeMetricsGrid').innerHTML = `
      <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 text-center">
        <div class="text-2xl sm:text-3xl font-extrabold text-navy-900">${m.schools_listed}</div>
        <div class="text-xs font-medium text-slate-500 mt-1">Schools Listed</div>
      </div>
      <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 text-center">
        <div class="text-2xl sm:text-3xl font-extrabold text-navy-900">${m.reports_received}</div>
        <div class="text-xs font-medium text-slate-500 mt-1">Reports Received</div>
      </div>
      <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 text-center">
        <div class="text-2xl sm:text-3xl font-extrabold text-amber-600">${m.reports_independently_verified}</div>
        <div class="text-xs font-medium text-slate-500 mt-1">Verified Deficits</div>
      </div>
      <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 text-center">
        <div class="text-2xl sm:text-3xl font-extrabold text-blue-600">${m.official_representations_submitted}</div>
        <div class="text-xs font-medium text-slate-500 mt-1">Representations</div>
      </div>
      <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 text-center">
        <div class="text-2xl sm:text-3xl font-extrabold text-indigo-600">${m.authority_responses_received}</div>
        <div class="text-xs font-medium text-slate-500 mt-1">Official Responses</div>
      </div>
      <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 text-center">
        <div class="text-2xl sm:text-3xl font-extrabold text-emerald-600">${m.issues_independently_resolved}</div>
        <div class="text-xs font-medium text-slate-500 mt-1">Verified Resolutions</div>
      </div>
    `;

    // Fetch funding summary
    const finRes = await fetch('/api/v1/finance/summary');
    const f = await finRes.json();
    const pct = Math.min(100, Math.round((f.amount_already_funded / (f.total_funding_target || 1)) * 100));
    document.getElementById('homeFundingCard').innerHTML = `
      <div class="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
        <div class="space-y-2 max-w-xl">
          <div class="inline-block px-2.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 text-xs font-bold uppercase tracking-wider border border-emerald-500/30">
            Limited Advance Funding Model
          </div>
          <h3 class="text-2xl font-bold">100% Financial Transparency</h3>
          <p class="text-xs text-slate-300 leading-relaxed">
            We raise only 1–2 months of approved operating budget in advance. Once our target of ₹${f.total_funding_target.toLocaleString()} is funded, donations automatically close.
          </p>
        </div>

        <div class="w-full md:w-80 bg-navy-950/60 p-5 rounded-xl border border-white/10 space-y-3">
          <div class="flex justify-between text-xs">
            <span class="text-slate-300 font-medium">Funded: ₹${f.amount_already_funded.toLocaleString()}</span>
            <span class="text-emerald-400 font-bold">${pct}%</span>
          </div>
          <div class="w-full h-3 bg-slate-700 rounded-full overflow-hidden">
            <div class="h-full bg-emerald-400 rounded-full transition-all duration-500" style="width: ${pct}%"></div>
          </div>
          <div class="flex justify-between items-center text-[11px] text-slate-400">
            <span>Target: ₹${f.total_funding_target.toLocaleString()}</span>
            <span>Needed: ₹${f.remaining_funding_needed.toLocaleString()}</span>
          </div>
          <button onclick="navigateTo('finance')" class="w-full py-2 bg-emerald-500 hover:bg-emerald-400 text-navy-950 font-bold text-xs rounded transition text-center block">
            Inspect Public Ledger & Contribute
          </button>
        </div>
      </div>
    `;

    // Fetch recent activity
    const actRes = await fetch('/api/v1/analytics/recent-activity');
    const activities = await actRes.json();
    const actList = document.getElementById('homeRecentActivityList');
    if (activities.length === 0) {
      actList.innerHTML = `<div class="p-4 bg-white rounded-lg border text-xs text-slate-400 text-center">No recent public events recorded yet.</div>`;
    } else {
      actList.innerHTML = activities.map(a => `
        <div class="p-4 bg-white rounded-xl border border-slate-200 shadow-sm flex items-center justify-between gap-4">
          <div class="flex items-center gap-3">
            <span class="w-2.5 h-2.5 rounded-full ${a.badge_variant === 'success' ? 'bg-emerald-500' : a.badge_variant === 'warning' ? 'bg-amber-500' : 'bg-blue-500'}"></span>
            <div>
              <div class="text-xs font-bold text-slate-900">${a.title}</div>
              <div class="text-[11px] text-slate-500">${a.school_name}</div>
            </div>
          </div>
          <div class="text-[11px] text-slate-400 whitespace-nowrap font-mono">${a.timestamp}</div>
        </div>
      `).join('');
    }
  } catch (err) {
    console.error('Error loading home data:', err);
  }
}

// ----------------------------------------------------
// 2. SCHOOLS DIRECTORY VIEW
// ----------------------------------------------------
async function renderSchools(container) {
  container.innerHTML = `
    <div class="max-w-7xl mx-auto px-4 py-8">
      <div class="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
        <div>
          <h1 class="text-2xl font-bold text-slate-900">Government School Intelligence Directory</h1>
          <p class="text-xs text-slate-500">Official UDISE+ baseline profiles with verified infrastructure tracking in Patna.</p>
        </div>
        <div class="flex gap-2 w-full md:w-auto">
          <input type="text" id="schoolSearchInput" oninput="handleSchoolSearch()" placeholder="Search school name or UDISE..." class="px-4 py-2 text-sm border border-slate-300 rounded-lg w-full md:w-80 focus:outline-none focus:ring-2 focus:ring-navy-900">
        </div>
      </div>

      <!-- Pilot Schools Highlight Banner -->
      <div class="bg-navy-900 text-white p-5 rounded-xl mb-6 flex items-center justify-between">
        <div class="space-y-1">
          <div class="text-xs text-emerald-400 font-bold uppercase tracking-wider">Patna Phase-1 Pilot</div>
          <div class="text-sm font-semibold">Active Monitoring at 3 Designated Government Schools</div>
        </div>
        <span class="px-3 py-1 bg-white/10 text-xs rounded border border-white/20">Patna Sadar & Danapur</span>
      </div>

      <!-- Schools Grid -->
      <div id="schoolsGrid" class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div class="p-8 text-center text-slate-400 col-span-3">Loading schools directory...</div>
      </div>
    </div>
  `;
  fetchAndRenderSchools();
}

async function fetchAndRenderSchools(query = '') {
  try {
    const res = await fetch(`/api/v1/schools?query=${encodeURIComponent(query)}`);
    const schools = await res.json();
    const grid = document.getElementById('schoolsGrid');

    if (schools.length === 0) {
      grid.innerHTML = `<div class="p-8 text-center text-slate-400 col-span-3">No government schools matched your search.</div>`;
      return;
    }

    grid.innerHTML = schools.map(s => `
      <div class="bg-white rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition p-5 flex flex-col justify-between">
        <div>
          <div class="flex justify-between items-start mb-2">
            <span class="text-[11px] font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">UDISE: ${s.udise_code}</span>
            ${s.is_pilot ? '<span class="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-100 text-emerald-800">PILOT</span>' : ''}
          </div>
          <h3 class="font-bold text-slate-900 text-base mb-1">${s.name}</h3>
          <p class="text-xs text-slate-500 mb-3">${s.locality_or_village ? s.locality_or_village + ', ' : ''}${s.block_name}, ${s.district_name}</p>
          <div class="text-xs text-slate-600 bg-slate-50 p-2.5 rounded-lg mb-4 space-y-1">
            <div><strong>Category:</strong> ${s.category}</div>
            <div><strong>Management:</strong> ${s.management_type}</div>
          </div>
        </div>
        <div class="flex gap-2 pt-2 border-t border-slate-100">
          <button onclick="viewSchoolDetail('${s.id}')" class="w-1/2 py-2 text-xs font-semibold rounded bg-navy-900 text-white hover:bg-navy-800 transition text-center">
            View Profile
          </button>
          <button onclick="reportIssueForSchool('${s.id}', '${escape(s.name)}')" class="w-1/2 py-2 text-xs font-semibold rounded bg-slate-100 text-slate-700 hover:bg-slate-200 transition text-center">
            Report Issue
          </button>
        </div>
      </div>
    `).join('');
  } catch (err) {
    console.error('Error loading schools:', err);
  }
}

let searchDebounce;
function handleSchoolSearch() {
  clearTimeout(searchDebounce);
  searchDebounce = setTimeout(() => {
    const val = document.getElementById('schoolSearchInput').value;
    fetchAndRenderSchools(val);
  }, 300);
}

async function viewSchoolDetail(schoolId) {
  try {
    const res = await fetch(`/api/v1/schools/${schoolId}`);
    const s = await res.json();
    const fac = s.facilities || {};

    const modal = document.createElement('div');
    modal.className = 'fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4';
    modal.innerHTML = `
      <div class="bg-white rounded-xl shadow-2xl max-w-2xl w-full p-6 relative max-h-[90vh] overflow-y-auto">
        <button onclick="this.closest('.fixed').remove()" class="absolute top-4 right-4 text-slate-400 hover:text-slate-600 font-bold text-lg">&times;</button>
        <div class="mb-4">
          <span class="text-xs font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-600">UDISE: ${s.udise_code}</span>
          <h2 class="text-xl font-bold text-slate-900 mt-1">${s.name}</h2>
          <p class="text-xs text-slate-500">${s.block_name}, ${s.district_name}</p>
        </div>

        <!-- Infrastructure Cards -->
        <h4 class="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">UDISE+ Infrastructure Baseline</h4>
        <div class="grid grid-cols-2 sm:grid-cols-3 gap-3 mb-4 text-xs">
          <div class="p-3 rounded-lg border ${fac.drinking_water_functional ? 'bg-emerald-50 border-emerald-200 text-emerald-900' : 'bg-rose-50 border-rose-200 text-rose-900'}">
            <div class="font-bold">Drinking Water</div>
            <div>${fac.drinking_water_functional ? 'Functional' : 'Non-Functional / Deficit'}</div>
          </div>
          <div class="p-3 rounded-lg border bg-slate-50 text-slate-800">
            <div class="font-bold">Boys Toilets</div>
            <div>${fac.boys_toilet_count || 0} unit(s)</div>
          </div>
          <div class="p-3 rounded-lg border bg-slate-50 text-slate-800">
            <div class="font-bold">Girls Toilets</div>
            <div>${fac.girls_toilet_count || 0} unit(s)</div>
          </div>
          <div class="p-3 rounded-lg border ${fac.electricity_functional ? 'bg-emerald-50 text-emerald-900' : 'bg-amber-50 text-amber-900'}">
            <div class="font-bold">Electricity</div>
            <div>${fac.electricity_functional ? 'Functional' : 'No Functional Power'}</div>
          </div>
          <div class="p-3 rounded-lg border bg-slate-50 text-slate-800">
            <div class="font-bold">Total Enrolment</div>
            <div>${fac.total_enrolment || 0} students</div>
          </div>
          <div class="p-3 rounded-lg border bg-slate-50 text-slate-800">
            <div class="font-bold">Teachers</div>
            <div>${fac.total_teachers || 0} faculty</div>
          </div>
        </div>

        <div class="p-3 bg-slate-50 rounded-lg text-[11px] text-slate-500 border mb-4">
          <strong>Data Confidence:</strong> ${fac.data_confidence || 'Official UDISE+ Public Record'}. Periodic baseline; not claimed as live sensor data.
        </div>

        <div class="flex justify-end gap-2">
          <button onclick="this.closest('.fixed').remove()" class="px-4 py-2 text-xs font-semibold rounded bg-slate-100 text-slate-700">Close</button>
          <button onclick="this.closest('.fixed').remove(); reportIssueForSchool('${s.id}', '${escape(s.name)}')" class="px-4 py-2 text-xs font-semibold rounded bg-navy-900 text-white">Report Condition</button>
        </div>
      </div>
    `;
    document.body.appendChild(modal);
  } catch (err) {
    showAlert('Failed to load school profile.', 'error');
  }
}

function reportIssueForSchool(schoolId, schoolName) {
  sessionStorage.setItem('sn_report_school_id', schoolId);
  sessionStorage.setItem('sn_report_school_name', unescape(schoolName));
  navigateTo('report');
}

// ----------------------------------------------------
// 3. REPORT AN ISSUE VIEW
// ----------------------------------------------------
async function renderReportIssue(container) {
  if (!authToken) {
    container.innerHTML = `
      <div class="max-w-xl mx-auto px-4 py-16 text-center">
        <div class="w-12 h-12 rounded-full bg-amber-100 text-amber-800 flex items-center justify-center mx-auto mb-4">
          <i data-lucide="lock" class="w-6 h-6"></i>
        </div>
        <h2 class="text-xl font-bold text-slate-900">Authenticated Citizen Reporting</h2>
        <p class="text-xs text-slate-600 mt-2 mb-6 leading-relaxed">
          To maintain credibility and prevent frivolous or fabricated allegations, reporting requires an authenticated adult citizen account.
          <strong>Your identity is permanently sealed and will never be published publicly.</strong>
        </p>
        <button onclick="openLoginModal()" class="px-6 py-2.5 rounded-lg bg-navy-900 text-white font-semibold text-sm hover:bg-navy-800 shadow">
          Sign In / Register to Submit Report
        </button>
      </div>
    `;
    return;
  }

  // Fetch categories and schools
  const [catRes, schRes] = await Promise.all([
    fetch('/api/v1/reports/categories'),
    fetch('/api/v1/schools')
  ]);
  const categories = await catRes.json();
  const schools = await schRes.json();

  const preselectedSchoolId = sessionStorage.getItem('sn_report_school_id') || '';

  container.innerHTML = `
    <div class="max-w-3xl mx-auto px-4 py-10">
      <div class="mb-6">
        <h1 class="text-2xl font-bold text-slate-900">Report a Government School Issue</h1>
        <p class="text-xs text-slate-500 mt-1">Submit verified ground observations. Your identity is strictly confidential and protected.</p>
      </div>

      <!-- Safeguarding Notice -->
      <div class="p-4 bg-blue-50 border border-blue-200 rounded-xl mb-6 text-xs text-blue-900 space-y-1">
        <div class="font-bold flex items-center gap-1.5"><i data-lucide="shield-alert" class="w-4 h-4"></i> Child Safeguarding & Privacy Standard:</div>
        <div>Please ensure uploaded photographs focus on physical infrastructure. <strong>Do NOT upload identifiable photos of children.</strong> All media undergoes human review before derivative publication.</div>
      </div>

      <form id="citizenReportForm" onsubmit="handleReportSubmit(event)" class="bg-white p-6 sm:p-8 rounded-xl border border-slate-200 shadow-sm space-y-5">
        <div>
          <label class="block text-xs font-semibold text-slate-700 mb-1">Target Government School *</label>
          <select id="reportSchoolId" required class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-navy-900">
            <option value="">Select Government School in Patna...</option>
            ${schools.map(s => `
              <option value="${s.id}" ${s.id === preselectedSchoolId ? 'selected' : ''}>
                ${s.name} (${s.block_name}) - UDISE: ${s.udise_code}
              </option>
            `).join('')}
          </select>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label class="block text-xs font-semibold text-slate-700 mb-1">Issue Category *</label>
            <select id="reportCategoryId" required class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-navy-900">
              <option value="">Select Category...</option>
              ${categories.map(c => `<option value="${c.id}">${c.title_en} (${c.title_hi})</option>`).join('')}
            </select>
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-700 mb-1">Location within Premises</label>
            <input type="text" id="reportLocationWithin" placeholder="e.g. Primary block 1st floor" class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg">
          </div>
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-700 mb-1">Issue Title *</label>
          <input type="text" id="reportTitle" required minlength="5" placeholder="e.g. Handpump non-functional for 2 weeks" class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-navy-900">
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-700 mb-1">Detailed Description of Condition *</label>
          <textarea id="reportDescription" required minlength="15" rows="4" placeholder="Describe the factual condition observed, duration of deficit, and impact on students..." class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-navy-900"></textarea>
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-700 mb-1">Supporting Photo Evidence (Stored in Private Vault)</label>
          <input type="file" id="reportEvidenceFile" accept="image/*,.pdf" class="w-full text-xs text-slate-600 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-navy-900 file:text-white hover:file:bg-navy-800">
          <p class="text-[11px] text-slate-400 mt-1">EXIF metadata will be automatically stripped. Raw file is access-restricted.</p>
        </div>

        <div class="flex items-start gap-2 pt-2 border-t">
          <input type="checkbox" id="reportDeclaration" required class="mt-0.5 rounded text-navy-900 focus:ring-navy-900">
          <label for="reportDeclaration" class="text-xs text-slate-600 leading-tight">
            <strong>Citizen Declaration:</strong> I declare that this report is based on genuine ground observation and is submitted in good faith for public interest.
          </label>
        </div>

        <button type="submit" id="submitReportBtn" class="w-full py-3 rounded-lg bg-navy-900 text-white font-bold text-sm hover:bg-navy-800 transition shadow">
          Submit Report for Independent Verification
        </button>
      </form>
    </div>
  `;
}

async function handleReportSubmit(e) {
  e.preventDefault();
  const btn = document.getElementById('submitReportBtn');
  btn.disabled = true;
  btn.innerText = 'Submitting & Encrypting...';

  try {
    const payload = {
      school_id: document.getElementById('reportSchoolId').value,
      category_id: document.getElementById('reportCategoryId').value,
      title: document.getElementById('reportTitle').value,
      description: document.getElementById('reportDescription').value,
      location_within_school: document.getElementById('reportLocationWithin').value || null,
      is_ongoing: true,
      reporter_declaration: document.getElementById('reportDeclaration').checked
    };

    const res = await fetch('/api/v1/reports', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authToken}`
      },
      body: JSON.stringify(payload)
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Submission failed');
    }

    const data = await res.json();
    const issueId = data.id;
    const trackingNo = data.tracking_number;

    // Upload file if selected
    const fileInput = document.getElementById('reportEvidenceFile');
    if (fileInput.files.length > 0) {
      const formData = new FormData();
      formData.append('file', fileInput.files[0]);

      await fetch(`/api/v1/reports/${issueId}/upload-evidence`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${authToken}` },
        body: formData
      });
    }

    sessionStorage.removeItem('sn_report_school_id');
    sessionStorage.removeItem('sn_report_school_name');

    showAlert(`Report submitted successfully! Tracking ID: ${trackingNo}`, 'success');
    navigateTo('track');
    setTimeout(() => {
      document.getElementById('trackIdInput').value = trackingNo;
      searchIssueTracking();
    }, 400);

  } catch (err) {
    showAlert(err.message, 'error');
  } finally {
    btn.disabled = false;
    btn.innerText = 'Submit Report for Independent Verification';
  }
}

// ----------------------------------------------------
// 4. TRACK AN ISSUE VIEW
// ----------------------------------------------------
function renderTrackIssue(container) {
  container.innerHTML = `
    <div class="max-w-4xl mx-auto px-4 py-8">
      <div class="mb-6 text-center">
        <h1 class="text-2xl font-bold text-slate-900">Track a Reported Issue</h1>
        <p class="text-xs text-slate-500 mt-1">Inspect live status history, formal representations, and independent ground verification.</p>
        <div class="max-w-md mx-auto mt-4 flex gap-2">
          <input type="text" id="trackIdInput" placeholder="Enter Tracking ID (e.g. SN-PAT-2026-0001)" class="w-full px-4 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-navy-900">
          <button onclick="searchIssueTracking()" class="px-5 py-2 bg-navy-900 text-white font-bold text-xs rounded-lg hover:bg-navy-800">
            Track
          </button>
        </div>
      </div>

      <div id="trackResultContainer"></div>
    </div>
  `;
}

async function searchIssueTracking() {
  const val = document.getElementById('trackIdInput').value.trim();
  if (!val) return;
  const container = document.getElementById('trackResultContainer');
  container.innerHTML = `<div class="p-8 text-center text-slate-400">Locating accountability dossier...</div>`;

  try {
    const res = await fetch(`/api/v1/reports/${encodeURIComponent(val)}`);
    if (!res.ok) {
      container.innerHTML = `<div class="p-6 bg-white rounded-xl border text-center text-rose-600 text-sm">Issue with reference "${val}" was not found.</div>`;
      return;
    }
    const issue = await res.json();

    const statusBadgeClass = {
      'RECEIVED': 'badge-pending',
      'UNDER_VERIFICATION': 'badge-pending',
      'VERIFIED': 'badge-action',
      'SENT_TO_AUTHORITY': 'badge-action',
      'RESOLVED_AND_INDEPENDENTLY_VERIFIED': 'badge-verified'
    }[issue.status] || 'badge-pending';

    container.innerHTML = `
      <div class="bg-white rounded-xl border border-slate-200 shadow-sm p-6 sm:p-8 space-y-6">
        <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2 border-b pb-4">
          <div>
            <span class="text-xs font-mono font-bold text-slate-600">${issue.tracking_number}</span>
            <h2 class="text-xl font-bold text-slate-900 mt-0.5">${issue.title}</h2>
            <p class="text-xs text-slate-500">${issue.school_name} (${issue.block_name}, ${issue.district_name})</p>
          </div>
          <span class="px-3 py-1 rounded-full text-xs font-bold ${statusBadgeClass}">${issue.status.replace(/_/g, ' ')}</span>
        </div>

        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-slate-400 mb-1">Public Factual Description</h4>
          <p class="text-sm text-slate-700 bg-slate-50 p-4 rounded-lg leading-relaxed">${issue.public_description || 'Condition under preliminary evidence review.'}</p>
        </div>

        <!-- Timeline of Verified Transitions -->
        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3">Verification & Redaction Timeline</h4>
          <div class="border-l-2 border-slate-200 ml-3 space-y-4">
            ${issue.status_history.map(h => `
              <div class="relative pl-6">
                <span class="absolute -left-1.5 top-1.5 w-3 h-3 rounded-full bg-navy-900 border-2 border-white"></span>
                <div class="text-xs font-bold text-slate-900">${h.new_status.replace(/_/g, ' ')}</div>
                <div class="text-[11px] text-slate-600 mt-0.5">${h.reason}</div>
                <div class="text-[10px] text-slate-400 font-mono mt-0.5">${new Date(h.timestamp).toLocaleString()}</div>
              </div>
            `).join('')}
          </div>
        </div>

        <div class="text-[11px] text-slate-400 p-3 bg-slate-50 rounded border text-center">
          Reporter identity is legally sealed under DPDP Act provisions. Only reviewed conditions and official representations are publicly displayed.
        </div>
      </div>
    `;
  } catch (err) {
    container.innerHTML = `<div class="p-6 bg-white rounded-xl border text-center text-rose-600 text-sm">Failed to retrieve report information.</div>`;
  }
}

// ----------------------------------------------------
// 5. ACCOUNTABILITY DASHBOARD
// ----------------------------------------------------
async function renderAccountability(container) {
  container.innerHTML = `
    <div class="max-w-7xl mx-auto px-4 py-8">
      <div class="mb-8">
        <h1 class="text-2xl font-bold text-slate-900">Public Authority Accountability Dashboard</h1>
        <p class="text-xs text-slate-500">Documenting submissions to public offices, response timelines, and verified ground improvements.</p>
      </div>

      <!-- Verified Issues Feed -->
      <div id="accountabilityIssuesFeed" class="space-y-4">
        <div class="p-8 text-center text-slate-400">Loading public accountability records...</div>
      </div>
    </div>
  `;

  try {
    const res = await fetch('/api/v1/reports/public');
    const issues = await res.json();
    const feed = document.getElementById('accountabilityIssuesFeed');

    if (issues.length === 0) {
      feed.innerHTML = `<div class="p-8 bg-white rounded-xl border text-center text-slate-400">No public issues published yet.</div>`;
      return;
    }

    feed.innerHTML = issues.map(i => `
      <div class="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div class="space-y-1">
          <div class="flex items-center gap-2">
            <span class="text-[10px] font-mono px-2 py-0.5 bg-slate-100 rounded text-slate-600 font-bold">${i.tracking_number}</span>
            <span class="text-xs font-semibold text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-100">${i.category_title_en}</span>
          </div>
          <h3 class="font-bold text-slate-900 text-base">${i.title}</h3>
          <p class="text-xs text-slate-500">${i.school_name} (${i.block_name}, ${i.district_name})</p>
        </div>

        <div class="flex items-center gap-3">
          <span class="px-3 py-1 rounded-full text-xs font-bold ${i.status.includes('RESOLVED') ? 'badge-verified' : 'badge-action'}">
            ${i.status.replace(/_/g, ' ')}
          </span>
          <button onclick="document.getElementById('trackIdInput').value = '${i.tracking_number}'; navigateTo('track'); searchIssueTracking();" class="px-3 py-1.5 text-xs font-semibold rounded bg-slate-100 text-slate-700 hover:bg-slate-200">
            Inspect Dossier
          </button>
        </div>
      </div>
    `).join('');
  } catch (err) {
    console.error(err);
  }
}

// ----------------------------------------------------
// 6. REPRESENTATIVES VIEW
// ----------------------------------------------------
async function renderRepresentatives(container) {
  container.innerHTML = `
    <div class="max-w-7xl mx-auto px-4 py-8">
      <div class="mb-8">
        <h1 class="text-2xl font-bold text-slate-900">Elected Representative Accountability</h1>
        <p class="text-xs text-slate-500">Documenting public promises and legislative activities of MLAs & MPs from authoritative public records.</p>
      </div>

      <div id="repsGrid" class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div class="p-8 text-center text-slate-400 col-span-2">Loading representative dossiers...</div>
      </div>
    </div>
  `;

  try {
    const res = await fetch('/api/v1/representatives?district=Patna');
    const reps = await res.json();
    const grid = document.getElementById('repsGrid');

    if (reps.length === 0) {
      grid.innerHTML = `<div class="p-8 bg-white rounded-xl border text-center text-slate-400 col-span-2">No representative records found.</div>`;
      return;
    }

    grid.innerHTML = reps.map(r => `
      <div class="bg-white rounded-xl border border-slate-200 shadow-sm p-6 space-y-4">
        <div class="flex justify-between items-start">
          <div>
            <h3 class="text-lg font-bold text-slate-900">${r.name}</h3>
            <p class="text-xs text-slate-500 font-medium">${r.position} — Constituency: <strong>${r.constituency_name}</strong>, Patna</p>
            <div class="text-[11px] text-slate-400 mt-0.5">Source: ${r.data_source}</div>
          </div>
          <span class="px-2.5 py-1 bg-slate-100 text-slate-700 text-xs font-bold rounded">
            ${r.commitments_count} Documented Promises
          </span>
        </div>

        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">Documented Public Commitments</h4>
          <div class="space-y-2">
            ${r.commitments.map(c => `
              <div class="p-3 bg-slate-50 rounded-lg text-xs space-y-1 border border-slate-100">
                <div class="font-bold text-slate-900">${c.title}</div>
                <div class="text-slate-600 italic text-[11px]">"${c.original_statement}"</div>
                <div class="flex justify-between items-center text-[10px] text-slate-400 pt-1 border-t">
                  <span>Status: <strong>${c.status}</strong></span>
                  <a href="${c.source_url}" target="_blank" class="text-blue-600 hover:underline">Source Link &rarr;</a>
                </div>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `).join('');
  } catch (err) {
    console.error(err);
  }
}

// ----------------------------------------------------
// 7. COMMUNITY POLLS VIEW
// ----------------------------------------------------
async function renderPolls(container) {
  container.innerHTML = `
    <div class="max-w-4xl mx-auto px-4 py-8">
      <div class="mb-8">
        <h1 class="text-2xl font-bold text-slate-900">Community Priority Polls</h1>
        <p class="text-xs text-slate-500">Authenticated citizen priority voting. Indicates participant preferences, not scientific survey representation.</p>
      </div>

      <div id="pollsList" class="space-y-6">
        <div class="p-8 text-center text-slate-400">Loading community priority polls...</div>
      </div>
    </div>
  `;

  try {
    const res = await fetch('/api/v1/polls', {
      headers: authToken ? { 'Authorization': `Bearer ${authToken}` } : {}
    });
    const polls = await res.json();
    const list = document.getElementById('pollsList');

    if (polls.length === 0) {
      list.innerHTML = `<div class="p-8 bg-white rounded-xl border text-center text-slate-400">No active polls at this time.</div>`;
      return;
    }

    list.innerHTML = polls.map(p => `
      <div class="bg-white rounded-xl border border-slate-200 shadow-sm p-6 sm:p-8 space-y-4">
        <div>
          <div class="flex justify-between items-center text-xs text-slate-500 mb-1">
            <span>District: <strong>${p.district_name}</strong></span>
            <span>Total Votes: <strong>${p.total_votes}</strong></span>
          </div>
          <h3 class="text-lg font-bold text-slate-900">${p.title}</h3>
          <p class="text-xs text-slate-600 mt-1">${p.description}</p>
        </div>

        <div class="space-y-3 pt-2">
          ${p.options.map(opt => {
            const votePct = p.total_votes > 0 ? Math.round((opt.vote_count / p.total_votes) * 100) : 0;
            return `
              <div class="p-3 rounded-lg border border-slate-200 hover:border-navy-900 transition flex flex-col gap-1.5 cursor-pointer" onclick="handleVote('${p.id}', '${opt.id}')">
                <div class="flex justify-between items-center text-xs font-semibold text-slate-800">
                  <span>${opt.option_text}</span>
                  <span class="text-slate-500 font-mono">${votePct}% (${opt.vote_count})</span>
                </div>
                <div class="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                  <div class="h-full bg-navy-900 rounded-full" style="width: ${votePct}%"></div>
                </div>
              </div>
            `;
          }).join('')}
        </div>

        <div class="text-[11px] text-slate-400 italic">
          * Authenticated voting only. 1 vote per registered citizen strictly enforced via cryptographic ballot hashing.
        </div>
      </div>
    `).join('');
  } catch (err) {
    console.error(err);
  }
}

async function handleVote(pollId, optionId) {
  if (!authToken) {
    showAlert('Please sign in to cast your vote in community priority polls.', 'warning');
    openLoginModal();
    return;
  }

  try {
    const res = await fetch(`/api/v1/polls/${pollId}/vote`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authToken}`
      },
      body: JSON.stringify({ option_id: optionId })
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Vote rejected');
    }

    showAlert('Vote recorded successfully! Thank you for participating.', 'success');
    renderPolls(document.getElementById('appContainer'));
  } catch (err) {
    showAlert(err.message, 'error');
  }
}

// ----------------------------------------------------
// 8. JAN SAHAYAK VOLUNTEER PROGRAMME
// ----------------------------------------------------
function renderVolunteer(container) {
  container.innerHTML = `
    <div class="max-w-4xl mx-auto px-4 py-10">
      <div class="bg-gradient-to-r from-navy-950 to-navy-900 text-white p-8 rounded-2xl shadow-xl mb-10 space-y-4">
        <div class="inline-block px-3 py-1 bg-emerald-500/20 text-emerald-300 text-xs font-bold uppercase rounded border border-emerald-500/30">
          Shiksha Nigrani Jan Sahayak Programme
        </div>
        <h1 class="text-3xl font-extrabold">Join as a Paid Area Volunteer</h1>
        <p class="text-xs sm:text-sm text-slate-300 leading-relaxed max-w-2xl">
          Every active area volunteer receives a fixed monthly stipend of <strong>₹1,000</strong>. The stipend is completely unconditional on complaint volume or outcomes.
        </p>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-8 mb-10">
        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-3">
          <h3 class="font-bold text-slate-900 text-base">Key Responsibilities</h3>
          <ul class="text-xs text-slate-600 space-y-2">
            <li>• ~3–4 hours of field contribution per week.</li>
            <li>• Conduct approx 2 planned school observations per month.</li>
            <li>• Adult community and parent interaction.</li>
            <li>• Verify physical ground conditions and documented resolutions.</li>
            <li>• Submit simple monthly activity report.</li>
          </ul>
        </div>

        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-3">
          <h3 class="font-bold text-slate-900 text-base">Strict Code of Conduct</h3>
          <ul class="text-xs text-slate-600 space-y-2">
            <li>• 100% nonpartisan; no political campaigning in initiative name.</li>
            <li>• Zero harassment, extortion, or threats to school staff.</li>
            <li>• No collection of donations or fees from citizens.</li>
            <li>• Strict child protection: never photograph or publish children's faces.</li>
          </ul>
        </div>
      </div>

      <!-- Application Form -->
      <div class="bg-white p-6 sm:p-8 rounded-xl border border-slate-200 shadow-sm">
        <h3 class="font-bold text-slate-900 text-lg mb-1">Jan Sahayak Application Form</h3>
        <p class="text-xs text-slate-500 mb-6">Open to residents of Patna district aged 18 and above.</p>

        <form id="volunteerApplicationForm" onsubmit="handleVolunteerApplicationSubmit(event)" class="space-y-4">
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-semibold text-slate-700 mb-1">Full Name *</label>
              <input type="text" id="volFullName" required placeholder="e.g. Suman Kumari" class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg">
            </div>
            <div>
              <label class="block text-xs font-semibold text-slate-700 mb-1">Age (Must be 18+) *</label>
              <input type="number" id="volAge" required min="18" max="75" placeholder="e.g. 21" class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg">
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-semibold text-slate-700 mb-1">Mobile Number *</label>
              <input type="tel" id="volPhone" required pattern="[0-9]{10}" placeholder="e.g. 9811223344" class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg">
            </div>
            <div>
              <label class="block text-xs font-semibold text-slate-700 mb-1">Email Address *</label>
              <input type="email" id="volEmail" required placeholder="e.g. suman@patna.org" class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg">
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-semibold text-slate-700 mb-1">Locality in Patna *</label>
              <input type="text" id="volLocality" required placeholder="e.g. Digha / Gardanibagh" class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg">
            </div>
            <div>
              <label class="block text-xs font-semibold text-slate-700 mb-1">Educational / Professional Background *</label>
              <input type="text" id="volEducation" required placeholder="e.g. B.Com Student, Patna College" class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg">
            </div>
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-700 mb-1">Statement of Motivation *</label>
            <textarea id="volMotivation" required minlength="20" rows="3" placeholder="Why do you wish to volunteer with Shiksha Nigrani?" class="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"></textarea>
          </div>

          <div class="flex items-start gap-2 pt-1">
            <input type="checkbox" id="volPolicyConsent" required class="mt-0.5 rounded text-navy-900 focus:ring-navy-900">
            <label for="volPolicyConsent" class="text-xs text-slate-600 leading-tight">
              I agree to abide by the Nonpartisan Volunteer Code of Conduct, Child Protection Safeguards, and acknowledge the fixed ₹1,000/month stipend policy.
            </label>
          </div>

          <button type="submit" id="submitVolBtn" class="w-full py-2.5 rounded-lg bg-navy-900 text-white font-bold text-sm hover:bg-navy-800 transition shadow">
            Submit Volunteer Application
          </button>
        </form>
      </div>
    </div>
  `;
}

async function handleVolunteerApplicationSubmit(e) {
  e.preventDefault();
  const btn = document.getElementById('submitVolBtn');
  btn.disabled = true;

  try {
    const payload = {
      full_name: document.getElementById('volFullName').value,
      age: parseInt(document.getElementById('volAge').value),
      phone: document.getElementById('volPhone').value,
      email: document.getElementById('volEmail').value,
      district_name: 'Patna',
      locality: document.getElementById('volLocality').value,
      education: document.getElementById('volEducation').value,
      weekly_hours_available: 4,
      motivation: document.getElementById('volMotivation').value,
      consent_to_policy: document.getElementById('volPolicyConsent').checked
    };

    const res = await fetch('/api/v1/volunteers/apply', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Application failed');
    }

    showAlert('Volunteer application submitted! Central coordinator will contact you for screening.', 'success');
    navigateTo('home');
  } catch (err) {
    showAlert(err.message, 'error');
  } finally {
    btn.disabled = false;
  }
}

// ----------------------------------------------------
// 9. FUNDING TRANSPARENCY & DONATION VIEW
// ----------------------------------------------------
async function renderFinance(container) {
  container.innerHTML = `
    <div class="max-w-4xl mx-auto px-4 py-8">
      <div class="mb-8">
        <h1 class="text-2xl font-bold text-slate-900">Financial Transparency & Limited Advance Funding</h1>
        <p class="text-xs text-slate-500">We raise only what is needed for 1–2 months of approved operations. Once funded, campaigns close automatically.</p>
      </div>

      <div id="financeSummaryContainer" class="space-y-6">
        <div class="p-8 text-center text-slate-400">Loading live financial ledger...</div>
      </div>
    </div>
  `;

  try {
    const res = await fetch('/api/v1/finance/summary');
    const f = await res.json();
    const isClosed = f.campaign_status === 'TARGET_REACHED_CLOSED' || f.remaining_funding_needed <= 0;
    const pct = Math.min(100, Math.round((f.amount_already_funded / (f.total_funding_target || 1)) * 100));

    document.getElementById('financeSummaryContainer').innerHTML = `
      <!-- Budget Formula Card -->
      <div class="bg-white p-6 sm:p-8 rounded-xl border border-slate-200 shadow-sm space-y-4">
        <div class="flex justify-between items-center text-xs">
          <span class="font-bold text-slate-700 uppercase tracking-wider">Formula Enforced Target</span>
          <span class="px-2.5 py-0.5 rounded font-bold ${isClosed ? 'bg-emerald-100 text-emerald-800' : 'bg-blue-100 text-blue-800'}">
            ${isClosed ? 'TARGET REACHED — CAMPAIGN CLOSED' : 'CAMPAIGN ACTIVE'}
          </span>
        </div>

        <div class="grid grid-cols-2 sm:grid-cols-4 gap-4 text-center py-2">
          <div class="bg-slate-50 p-3 rounded-lg border">
            <div class="text-[11px] text-slate-500">Monthly Budget</div>
            <div class="text-base font-bold text-slate-900">₹${f.current_approved_monthly_budget.toLocaleString()}</div>
          </div>
          <div class="bg-slate-50 p-3 rounded-lg border">
            <div class="text-[11px] text-slate-500">2-Month Target</div>
            <div class="text-base font-bold text-slate-900">₹${f.total_funding_target.toLocaleString()}</div>
          </div>
          <div class="bg-slate-50 p-3 rounded-lg border">
            <div class="text-[11px] text-slate-500">Funds in Treasury</div>
            <div class="text-base font-bold text-emerald-600">₹${f.amount_already_funded.toLocaleString()}</div>
          </div>
          <div class="bg-slate-50 p-3 rounded-lg border">
            <div class="text-[11px] text-slate-500">Remaining Needed</div>
            <div class="text-base font-bold ${isClosed ? 'text-slate-400' : 'text-amber-600'}">₹${f.remaining_funding_needed.toLocaleString()}</div>
          </div>
        </div>

        <div>
          <div class="w-full h-3 bg-slate-100 rounded-full overflow-hidden">
            <div class="h-full bg-emerald-500 rounded-full" style="width: ${pct}%"></div>
          </div>
          <div class="text-right text-[11px] text-slate-400 mt-1">${pct}% of 2-month operating requirement secured</div>
        </div>
      </div>

      <!-- Sandbox Contribution Form -->
      <div class="bg-white p-6 sm:p-8 rounded-xl border border-slate-200 shadow-sm space-y-4">
        <h3 class="font-bold text-slate-900 text-base">Sandbox Citizen Contribution</h3>
        <p class="text-xs text-slate-500">Simulate a sandbox payment to verify ledger reconciliation and auto-closure.</p>

        ${isClosed ? `
          <div class="p-4 bg-emerald-50 border border-emerald-200 rounded-lg text-xs text-emerald-900 font-medium">
            <strong>Target Met!</strong> All approved operating funds for this period have been secured. The system is not accepting further donations.
          </div>
        ` : `
          <form onsubmit="handleDonationSimulation(event)" class="space-y-3">
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-semibold text-slate-700 mb-1">Contribution Amount (₹)</label>
                <input type="number" id="donateAmount" min="50" max="${f.remaining_funding_needed}" value="${Math.min(500, f.remaining_funding_needed)}" class="w-full px-3 py-2 text-sm border rounded-lg">
              </div>
              <div>
                <label class="block text-xs font-semibold text-slate-700 mb-1">Your Name</label>
                <input type="text" id="donateName" placeholder="Dr. S. K. Sinha" class="w-full px-3 py-2 text-sm border rounded-lg">
              </div>
            </div>
            <div>
              <label class="block text-xs font-semibold text-slate-700 mb-1">Email</label>
              <input type="email" id="donateEmail" required placeholder="donor@bihar.org" class="w-full px-3 py-2 text-sm border rounded-lg">
            </div>
            <button type="submit" id="donateBtn" class="w-full py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-sm transition shadow">
              Contribute in Sandbox Mode
            </button>
          </form>
        `}
      </div>

      <!-- Public Income & Expense Ledger -->
      <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-3">
        <h3 class="font-bold text-slate-900 text-sm">Recent Public Ledger Entries</h3>
        <div class="divide-y text-xs">
          ${f.recent_donations.map(d => `
            <div class="py-2.5 flex justify-between items-center">
              <div>
                <span class="font-semibold text-slate-800">${d.donor_display_name}</span>
                <span class="text-[10px] text-slate-400 block">${d.paid_at ? new Date(d.paid_at).toLocaleDateString() : 'Confirmed'}</span>
              </div>
              <span class="font-bold text-emerald-600">+₹${d.amount.toLocaleString()}</span>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  } catch (err) {
    console.error(err);
  }
}

async function handleDonationSimulation(e) {
  e.preventDefault();
  const btn = document.getElementById('donateBtn');
  btn.disabled = true;

  try {
    // 1. Get active campaign id
    const resSummary = await fetch('/api/v1/finance/summary');
    const f = await resSummary.json();

    // Fetch active campaign from db
    const initRes = await fetch('/api/v1/finance/donate/initiate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        campaign_id: "default", // Backend resolves active campaign
        amount: parseFloat(document.getElementById('donateAmount').value),
        donor_display_name: document.getElementById('donateName').value || 'Anonymous Citizen',
        donor_email: document.getElementById('donateEmail').value
      })
    });

    const initData = await initRes.json();
    if (!initRes.ok) throw new Error(initData.detail || 'Initiation failed');

    // 2. Trigger webhook simulation
    const whRes = await fetch('/api/v1/finance/donate/webhook', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        gateway_payment_id: `pay_mock_${Date.now()}`,
        idempotency_key: initData.idempotency_key,
        amount: initData.amount,
        signature: 'mock_test_signature'
      })
    });

    showAlert(`Sandbox donation of ₹${initData.amount} processed! Ledger updated.`, 'success');
    renderFinance(document.getElementById('appContainer'));
  } catch (err) {
    showAlert(err.message, 'error');
  } finally {
    btn.disabled = false;
  }
}

// ----------------------------------------------------
// 10. ABOUT US VIEW
// ----------------------------------------------------
function renderAbout(container) {
  container.innerHTML = `
    <div class="max-w-4xl mx-auto px-4 py-10 space-y-8">
      <div>
        <h1 class="text-3xl font-bold text-slate-900">About Shiksha Nigrani (शिक्षा निगरानी)</h1>
        <p class="text-sm text-slate-500 mt-1">An independent, nonpartisan, citizen-led public accountability initiative initially focused on government schools in Bihar.</p>
      </div>

      <div class="bg-white p-6 sm:p-8 rounded-xl border border-slate-200 shadow-sm space-y-4">
        <h3 class="font-bold text-slate-900 text-lg">Our Nonpartisan Pledge</h3>
        <p class="text-xs sm:text-sm text-slate-600 leading-relaxed">
          Shiksha Nigrani is not affiliated with any political party, religious organization, or commercial entity. We do not claim powers we do not possess. We cannot force an official to act; we document, submit, follow up, escalate through lawful channels, and publish accurate accountability records.
        </p>
        <div class="p-4 bg-slate-50 rounded-lg text-xs text-slate-700 border">
          <strong>Core Principle:</strong> Every citizen has the right to transparent, reliable public schooling. Every public authority has the statutory responsibility to serve.
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-2">
          <h4 class="font-bold text-slate-900 text-sm">Child Protection & Safeguarding</h4>
          <p class="text-xs text-slate-600 leading-relaxed">
            The platform is adult-only in its initial release. We enforce strict human moderation to ensure no identifiable photographs or personal data of school children are ever published publicly.
          </p>
        </div>

        <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-2">
          <h4 class="font-bold text-slate-900 text-sm">DPDP Act 2023 Compliance</h4>
          <p class="text-xs text-slate-600 leading-relaxed">
            All citizen data is collected with explicit consent. Reporter identities are sealed to prevent local harassment or retaliation.
          </p>
        </div>
      </div>
    </div>
  `;
}

// ----------------------------------------------------
// 11. ADMIN & REVIEWER WORKSPACE
// ----------------------------------------------------
async function renderAdmin(container) {
  if (!authToken) {
    container.innerHTML = `
      <div class="max-w-md mx-auto px-4 py-16 text-center">
        <div class="w-12 h-12 bg-navy-100 text-navy-900 rounded-full flex items-center justify-center mx-auto mb-4">
          <i data-lucide="shield" class="w-6 h-6"></i>
        </div>
        <h2 class="text-xl font-bold text-slate-900">Staff & Reviewer Access</h2>
        <p class="text-xs text-slate-500 mt-2 mb-6">Staff portal for evidence verification, liaison representations, and volunteer management.</p>
        <button onclick="openLoginModal()" class="px-6 py-2.5 bg-navy-900 text-white font-semibold text-sm rounded-lg">
          Sign In as Admin / Reviewer
        </button>
      </div>
    `;
    return;
  }

  container.innerHTML = `
    <div class="max-w-7xl mx-auto px-4 py-8">
      <div class="flex justify-between items-center mb-8">
        <div>
          <h1 class="text-2xl font-bold text-slate-900">Administrative & Verification Console</h1>
          <p class="text-xs text-slate-500">Authorized tools for evidence review, representation generation, and volunteer stipends.</p>
        </div>
        <span class="px-3 py-1 bg-navy-900 text-white text-xs font-bold rounded-lg font-mono">STAFF MODE</span>
      </div>

      <div class="bg-white rounded-xl border border-slate-200 shadow-sm p-6 mb-8">
        <h3 class="font-bold text-slate-900 text-sm mb-4">Verification Queue (Pending Evidence Reviews)</h3>
        <div id="adminVerificationQueue">
          <div class="text-xs text-slate-400">Loading pending reports...</div>
        </div>
      </div>
    </div>
  `;

  try {
    const res = await fetch('/api/v1/verification/queue', {
      headers: { 'Authorization': `Bearer ${authToken}` }
    });
    const queue = await res.json();
    const queueContainer = document.getElementById('adminVerificationQueue');

    if (!Array.isArray(queue) || queue.length === 0) {
      queueContainer.innerHTML = `<div class="p-6 bg-slate-50 rounded-lg text-xs text-slate-400 text-center">Verification queue is currently clear. No pending items.</div>`;
      return;
    }

    queueContainer.innerHTML = queue.map(i => `
      <div class="p-4 border rounded-lg mb-3 flex flex-col md:flex-row justify-between items-start md:items-center gap-3">
        <div>
          <div class="text-xs font-mono font-bold text-slate-600">${i.tracking_number} — Status: <strong>${i.status}</strong></div>
          <div class="text-sm font-bold text-slate-900">${i.title}</div>
          <div class="text-xs text-slate-500">${i.school_name} (${i.block_name})</div>
        </div>
        <button onclick="openReviewModal('${i.id}', '${escape(i.title)}')" class="px-4 py-2 bg-navy-900 text-white text-xs font-semibold rounded hover:bg-navy-800">
          Conduct Verification Review
        </button>
      </div>
    `).join('');
  } catch (err) {
    document.getElementById('adminVerificationQueue').innerHTML = `<div class="text-xs text-rose-500">Access denied or error loading queue.</div>`;
  }
}

function openReviewModal(issueId, title) {
  const modal = document.createElement('div');
  modal.className = 'fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4';
  modal.innerHTML = `
    <div class="bg-white rounded-xl shadow-2xl max-w-lg w-full p-6 relative max-h-[90vh] overflow-y-auto">
      <button onclick="this.closest('.fixed').remove()" class="absolute top-4 right-4 text-slate-400 font-bold text-lg">&times;</button>
      <h3 class="text-base font-bold text-slate-900 mb-1">Verification Review</h3>
      <p class="text-xs text-slate-500 mb-4">${unescape(title)}</p>

      <form onsubmit="handleReviewSubmit(event, '${issueId}')" class="space-y-3 text-xs">
        <div>
          <label class="block font-semibold mb-1">Verification Outcome</label>
          <select id="revOutcome" class="w-full p-2 border rounded">
            <option value="CONFIRMED">CONFIRMED (Evidence corroborates condition)</option>
            <option value="PARTIALLY_CONFIRMED">PARTIALLY CONFIRMED</option>
            <option value="REQUIRES_FURTHER_EVIDENCE">REQUIRES FURTHER EVIDENCE</option>
            <option value="NOT_SUBSTANTIATED">NOT SUBSTANTIATED</option>
          </select>
        </div>

        <div>
          <label class="block font-semibold mb-1">Review Notes</label>
          <textarea id="revNotes" required minlength="10" rows="3" placeholder="Document reasons for verification decision..." class="w-full p-2 border rounded"></textarea>
        </div>

        <div class="space-y-1.5 p-3 bg-slate-50 rounded border">
          <div class="font-bold">Checklist Assessment:</div>
          <label class="flex items-center gap-2"><input type="checkbox" id="chkSchool" checked> School correctly identified</label>
          <label class="flex items-center gap-2"><input type="checkbox" id="chkCondition" checked> Claimed condition visible in evidence</label>
          <label class="flex items-center gap-2"><input type="checkbox" id="chkChildren" checked> Confirmed NO identifiable child imagery</label>
        </div>

        <div class="flex items-start gap-2 pt-1">
          <input type="checkbox" id="revNoConflict" required class="mt-0.5">
          <label for="revNoConflict" class="font-semibold text-slate-700">I declare that I have NO personal conflict of interest regarding this report or school.</label>
        </div>

        <button type="submit" class="w-full py-2.5 bg-navy-900 text-white font-bold rounded">Record Verification Decision</button>
      </form>
    </div>
  `;
  document.body.appendChild(modal);
}

async function handleReviewSubmit(e, issueId) {
  e.preventDefault();
  try {
    const payload = {
      outcome: document.getElementById('revOutcome').value,
      notes: document.getElementById('revNotes').value,
      conflict_of_interest_declared: document.getElementById('revNoConflict').checked,
      checklist: {
        school_correctly_identified: document.getElementById('chkSchool').checked,
        evidence_is_relevant: true,
        incident_date_known: true,
        claimed_condition_visible: document.getElementById('chkCondition').checked,
        corroborating_info_available: true,
        misleading_context_checked: true,
        no_child_identifying_details: document.getElementById('chkChildren').checked,
        field_verification_required: false
      }
    };

    const res = await fetch(`/api/v1/verification/${issueId}/review`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authToken}`
      },
      body: JSON.stringify(payload)
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Review failed');
    }

    showAlert('Verification decision recorded! Issue status transitioned.', 'success');
    document.querySelector('.fixed.inset-0').remove();
    renderAdmin(document.getElementById('appContainer'));
  } catch (err) {
    showAlert(err.message, 'error');
  }
}

// ----------------------------------------------------
// AUTH MODAL & LOGIC
// ----------------------------------------------------
function openLoginModal() {
  document.getElementById('loginModal').classList.remove('hidden');
}
function closeLoginModal() {
  document.getElementById('loginModal').classList.add('hidden');
}
function switchAuthTab(tab) {
  const lBtn = document.getElementById('tabLoginBtn');
  const rBtn = document.getElementById('tabRegisterBtn');
  const lForm = document.getElementById('loginForm');
  const rForm = document.getElementById('registerForm');
  const title = document.getElementById('modalAuthTitle');

  if (tab === 'login') {
    lBtn.className = 'w-1/2 pb-2 text-navy-900 border-b-2 border-navy-900';
    rBtn.className = 'w-1/2 pb-2 text-slate-400 hover:text-slate-700';
    lForm.classList.remove('hidden');
    rForm.classList.add('hidden');
    title.innerText = 'Citizen Sign In';
  } else {
    rBtn.className = 'w-1/2 pb-2 text-navy-900 border-b-2 border-navy-900';
    lBtn.className = 'w-1/2 pb-2 text-slate-400 hover:text-slate-700';
    rForm.classList.remove('hidden');
    lForm.classList.add('hidden');
    title.innerText = 'Create Citizen Account';
  }
}

async function handleLoginSubmit(e) {
  e.preventDefault();
  try {
    const res = await fetch('/api/v1/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        phone_or_email: document.getElementById('loginIdentifier').value.trim(),
        password: document.getElementById('loginPassword').value
      })
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Invalid login');
    }

    const data = await res.json();
    localStorage.setItem('sn_token', data.access_token);
    localStorage.setItem('sn_user', JSON.stringify({ user_id: data.user_id, full_name: data.full_name, roles: data.roles }));
    authToken = data.access_token;
    currentUser = { user_id: data.user_id, full_name: data.full_name, roles: data.roles };

    updateAuthHeader();
    closeLoginModal();
    showAlert(`Welcome back, ${data.full_name}!`, 'success');
  } catch (err) {
    showAlert(err.message, 'error');
  }
}

async function handleRegisterSubmit(e) {
  e.preventDefault();
  try {
    const res = await fetch('/api/v1/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        phone: document.getElementById('regPhone').value.trim(),
        password: document.getElementById('regPassword').value,
        full_name: document.getElementById('regFullName').value.trim(),
        preferred_language: 'hi',
        district: 'Patna',
        block: document.getElementById('regBlock').value.trim() || 'Patna Sadar',
        consent_given: document.getElementById('regConsent').checked
      })
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Registration failed');
    }

    const data = await res.json();
    localStorage.setItem('sn_token', data.access_token);
    localStorage.setItem('sn_user', JSON.stringify({ user_id: data.user_id, full_name: data.full_name, roles: data.roles }));
    authToken = data.access_token;
    currentUser = { user_id: data.user_id, full_name: data.full_name, roles: data.roles };

    updateAuthHeader();
    closeLoginModal();
    showAlert(`Registration complete! Welcome, ${data.full_name}.`, 'success');
  } catch (err) {
    showAlert(err.message, 'error');
  }
}
