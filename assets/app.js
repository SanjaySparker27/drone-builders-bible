// ============ NAV ACTIVE STATE ============
const navLinks = document.querySelectorAll('.nav a');
const sections = document.querySelectorAll('section');
window.addEventListener('scroll', () => {
  let current = '';
  sections.forEach(s => {
    const top = s.offsetTop - 150;
    if (window.scrollY >= top) current = s.id;
  });
  navLinks.forEach(a => {
    a.classList.remove('active');
    if (a.getAttribute('href') === '#' + current) a.classList.add('active');
  });
});

// ============ TAB SWITCHING ============
function showAPTab(evt, tabId) {
  document.querySelectorAll('#ap-frame, #ap-thrust, #ap-pid, #ap-filter, #ap-batt, #ap-safety').forEach(e => e.classList.remove('active'));
  document.querySelectorAll('#ardupilot .tab').forEach(e => e.classList.remove('active'));
  document.getElementById(tabId).classList.add('active');
  evt.currentTarget.classList.add('active');
}

// ============ CALC 1: BUILD PROFILER ============
function calcBuild() {
  const frame = +document.getElementById('b_frame').value;
  const motor = +document.getElementById('b_motor').value;
  const count = +document.getElementById('b_motor_count').value;
  const batt = +document.getElementById('b_batt').value;
  const payload = +document.getElementById('b_payload').value;
  const thrust = +document.getElementById('b_thrust').value;

  const auw = frame + (motor * count) + batt + payload;
  const totalThrust = thrust * count;
  const twr = totalThrust / auw;
  const hoverPerMotor = auw / count;
  const hoverPct = hoverPerMotor / thrust;

  document.getElementById('b_auw').textContent = auw.toFixed(0);
  document.getElementById('b_twr').textContent = twr.toFixed(2) + ':1';
  document.getElementById('b_hov_g').textContent = hoverPerMotor.toFixed(0);
  document.getElementById('b_hov_pct').textContent = (hoverPct).toFixed(2);

  let verdict, cls;
  if (twr < 1.8) { verdict = '⚠ UNSAFE — add thrust'; cls = 'err'; }
  else if (twr < 2.5) { verdict = '○ SAFE for cinema/cargo'; cls = 'warn'; }
  else if (twr < 4) { verdict = '✓ GOOD long-range'; cls = 'ok'; }
  else if (twr < 6) { verdict = '✓ GREAT freestyle'; cls = 'ok'; }
  else { verdict = '✓ RACE-READY'; cls = 'cyan'; }
  const twrEl = document.getElementById('b_twr');
  twrEl.className = 'val ' + cls;
  document.getElementById('b_twr_verdict').textContent = verdict;
}

// ============ PRESETS ============
function loadPreset(type) {
  const presets = {
    cinewhoop: { b_frame: 130, b_motor: 8, b_motor_count: 4, b_batt: 90, b_payload: 30, b_thrust: 180 },
    '5race': { b_frame: 280, b_motor: 30, b_motor_count: 4, b_batt: 220, b_payload: 50, b_thrust: 1400 },
    '7lr': { b_frame: 550, b_motor: 55, b_motor_count: 4, b_batt: 710, b_payload: 0, b_thrust: 1500 },
    '8heavy': { b_frame: 700, b_motor: 85, b_motor_count: 4, b_batt: 1100, b_payload: 300, b_thrust: 2400 },
    '15cine': { b_frame: 1500, b_motor: 200, b_motor_count: 6, b_batt: 2500, b_payload: 1500, b_thrust: 2800 }
  };
  const p = presets[type];
  Object.keys(p).forEach(k => document.getElementById(k).value = p[k]);
  calcAll();
}

// ============ CALC 2: FLIGHT TIME ============
function calcFlight() {
  const cap = +document.getElementById('f_cap').value;
  const cells = +document.getElementById('f_cells').value;
  const usable = +document.getElementById('f_usable').value / 100;
  const hoverA = +document.getElementById('f_hover_a').value;
  const speed = +document.getElementById('f_speed').value;

  const voltNom = cells * 3.7;
  const wh = (cap / 1000) * voltNom;
  const usableAh = (cap / 1000) * usable;
  const hoverMin = (usableAh / hoverA) * 60;
  // Cruise typically 0.55× hover current at optimal speed
  const cruiseFactor = speed > 0 ? 0.55 + Math.max(0, (speed - 15)) * 0.015 : 1.0;
  const cruiseA = hoverA * cruiseFactor;
  const cruiseMin = speed > 0 ? (usableAh / cruiseA) * 60 : hoverMin;
  const rangeKm = speed > 0 ? (speed * cruiseMin * 60) / 1000 : 0;

  document.getElementById('f_wh').textContent = wh.toFixed(1);
  document.getElementById('f_hover_min').textContent = hoverMin.toFixed(1);
  document.getElementById('f_cruise_min').textContent = cruiseMin.toFixed(1);
  document.getElementById('f_range').textContent = speed > 0 ? rangeKm.toFixed(1) : '—';
  document.getElementById('f_cruise_sub').textContent = speed > 0 ? `at ${speed} m/s` : 'hover only';
}

// ============ CALC 3: ESC SIZING ============
function calcESC() {
  const mA = +document.getElementById('e_motor_a').value;
  const count = +document.getElementById('e_count').value;
  const len = +document.getElementById('e_wire_len').value;
  const v = +document.getElementById('e_volts').value;

  const esc4in1 = Math.ceil(mA * count * 0.3 * 1.2 + mA * 1.3); // 4in1 handles brief bursts unevenly
  const escSingle = Math.ceil(mA * 1.3);
  const totalA = mA * count;
  const power = totalA * v;

  // AWG selection based on total current and reasonable voltage drop
  let awg;
  if (totalA < 60) awg = '14 AWG';
  else if (totalA < 100) awg = '12 AWG';
  else if (totalA < 150) awg = '10 AWG';
  else if (totalA < 200) awg = '8 AWG';
  else awg = '6 AWG';

  document.getElementById('e_esc_4in1').textContent = esc4in1;
  document.getElementById('e_esc_single').textContent = escSingle;
  document.getElementById('e_awg').textContent = awg;
  document.getElementById('e_power').textContent = (power / 1000).toFixed(1) + 'kW';
}

// ============ CALC 4: GYRO FILTER ============
function calcGyro() {
  const prop = +document.getElementById('g_prop').value;
  const kv = +document.getElementById('g_kv').value;
  const v = +document.getElementById('g_v').value;
  const hover = +document.getElementById('g_hover').value / 100;

  const maxRpm = kv * v;
  const hoverRpm = maxRpm * Math.sqrt(hover); // prop loads non-linearly
  const fundFreq = hoverRpm / 60;

  // Gyro filter = 2.5× fundamental for safety, clamped to [40, 120]
  let gyroFilt = Math.round(Math.max(40, Math.min(120, fundFreq * 1.8)));
  // But for larger props, lower absolute cap
  if (prop >= 13) gyroFilt = Math.min(gyroFilt, 40);
  else if (prop >= 10) gyroFilt = Math.min(gyroFilt, 60);
  else if (prop >= 7) gyroFilt = Math.min(gyroFilt, 80);

  const hntchBw = Math.round(fundFreq * 0.5);

  document.getElementById('g_rpm').textContent = Math.round(hoverRpm);
  document.getElementById('g_freq').textContent = fundFreq.toFixed(0);
  document.getElementById('g_gyro').textContent = gyroFilt;
  document.getElementById('g_bw').textContent = hntchBw;
}

// ============ CALC 5: PID ESTIMATOR ============
function calcPID() {
  const prop = +document.getElementById('p_prop').value;
  const auw = +document.getElementById('p_auw').value;

  // Rate P scales down for big props, up for small; AUW also matters
  // Reference: 5" 500g → 0.135; 10" 2000g → 0.10; 3" 150g → 0.11
  let rateP;
  if (prop <= 4) rateP = 0.100;
  else if (prop <= 5) rateP = 0.135;
  else if (prop <= 7) rateP = 0.13;
  else if (prop <= 10) rateP = 0.11;
  else if (prop <= 15) rateP = 0.09;
  else rateP = 0.07;

  // Adjust for AUW (ref mass for prop size)
  const refMass = prop * prop * 20; // rough scaling
  const massAdj = Math.pow(refMass / auw, 0.25);
  rateP = rateP * massAdj;

  const rateD = rateP * 0.035;
  const angleP = prop >= 10 ? 6.0 : 4.5;

  document.getElementById('p_rp').textContent = rateP.toFixed(3);
  document.getElementById('p_ri').textContent = rateP.toFixed(3);
  document.getElementById('p_rd').textContent = rateD.toFixed(4);
  document.getElementById('p_ap').textContent = angleP.toFixed(1);
}

// ============ CALC 6: CELL VOLTAGE ============
function calcCell() {
  const chem = document.getElementById('c_chem').value;
  const cells = +document.getElementById('c_cells').value;
  const p = +document.getElementById('c_p').value;
  const cellCap = +document.getElementById('c_cell_cap').value;

  const limits = {
    lipo: { max: 4.20, low: 3.40, crit: 3.30 },
    lihv: { max: 4.35, low: 3.50, crit: 3.30 },
    liion: { max: 4.20, low: 3.20, crit: 2.80 }
  };
  const l = limits[chem];

  document.getElementById('c_max').textContent = (cells * l.max).toFixed(2);
  document.getElementById('c_low').textContent = (cells * l.low).toFixed(2);
  document.getElementById('c_crit').textContent = (cells * l.crit).toFixed(2);
  document.getElementById('c_cap_total').textContent = (cellCap * p).toLocaleString();
}

// ============ CALC 7: RF RANGE ============
function calcRF() {
  const tx = +document.getElementById('r_tx').value;
  const rx = +document.getElementById('r_rx').value;
  const freq = +document.getElementById('r_freq').value;
  const ant = +document.getElementById('r_ant').value;

  // TX in dBm
  const txDbm = 10 * Math.log10(tx);
  // Link budget
  const linkBudget = txDbm - rx + ant;
  // FSPL @ 1m = 20log10(4π * 1m / wavelength_m) = 20log10(4π * freq_MHz / 300)
  // FSPL(d, f) in dB = 20log(d_km) + 20log(f_MHz) + 32.45
  // Solve for d: d = 10^((linkBudget - 32.45 - 20log(f)) / 20) km
  const maxRangeKm = Math.pow(10, (linkBudget - 32.45 - 20 * Math.log10(freq)) / 20);
  const safeRangeKm = maxRangeKm * Math.pow(10, -20/20); // 20dB margin
  // Fresnel zone 60% clearance at midpoint
  // F1 = 17.32 × sqrt(d/4f_GHz) km inputs m output
  const freqGhz = freq / 1000;
  const minAlt = 17.32 * Math.sqrt(maxRangeKm / (4 * freqGhz)) * 0.6;

  document.getElementById('r_range').textContent = maxRangeKm.toFixed(1);
  document.getElementById('r_safe').textContent = safeRangeKm.toFixed(1);
  document.getElementById('r_alt').textContent = minAlt.toFixed(1);
  document.getElementById('r_budget').textContent = linkBudget.toFixed(0);
}

// ============ CALC 8: PAYLOAD IMPACT ============
function calcPayload() {
  const clean = +document.getElementById('pl_auw').value;
  const cleanTime = +document.getElementById('pl_time').value;
  const mtow = +document.getElementById('pl_mtow').value;
  const pl = +document.getElementById('pl_pl').value;

  const total = clean + pl;
  // Flight time scales roughly with sqrt(1 / mass) at constant battery energy
  // (hover power ~ mass^1.5, energy fixed, so time ~ mass^-1.5)
  // But usable range limited by battery sag too: use exponent 1.3 as compromise
  const newTime = cleanTime * Math.pow(clean / total, 1.3);
  const mtowPct = (total / mtow) * 100;
  const loss = ((cleanTime - newTime) / cleanTime) * 100;

  let verdict;
  if (mtowPct < 60) verdict = '✓ comfortable margin';
  else if (mtowPct < 85) verdict = '○ acceptable';
  else if (mtowPct <= 100) verdict = '⚠ at limit — reduce TWR loss';
  else verdict = '× EXCEEDS MTOW — unsafe';

  document.getElementById('pl_total').textContent = total.toFixed(0);
  document.getElementById('pl_new_time').textContent = newTime.toFixed(1);
  document.getElementById('pl_mtow_pct').textContent = mtowPct.toFixed(0) + '%';
  document.getElementById('pl_verdict').textContent = verdict;
  document.getElementById('pl_loss').textContent = loss.toFixed(0);
}

// ============ BIND ALL INPUTS ============
function calcAll() {
  calcBuild();
  calcFlight();
  calcESC();
  calcGyro();
  calcPID();
  calcCell();
  calcRF();
  calcPayload();
}

document.querySelectorAll('.calc input, .calc select').forEach(el => {
  el.addEventListener('input', calcAll);
  el.addEventListener('change', calcAll);
});

// Initial render
calcAll();
