// Business Tools theme picker (v2.32). App UI chrome ONLY: report/export
// artwork is drawn on canvas with its own colours and never reads these
// variables, so PNG/PDF/WhatsApp/QR poster output is unchanged by theme.
// Choice persists device-only in localStorage; classic = today's look and
// injects no overrides at all, so nothing changes until he picks a theme.
(function () {
  var KEY = 'businessTools.theme.v1';
  var THEMES = {
    classic: null,
    lavender: { bg: '#f4f3fa', card: '#ffffff', ink: '#171a2e', muted: '#565a7d', line: '#e3e1f2', accent: '#5454d4', soft: '#eceaf7' },
    slate:    { bg: '#f4f5f7', card: '#ffffff', ink: '#1c2430', muted: '#4f5a68', line: '#e0e5ec', accent: '#334155', soft: '#e9edf2' },
    dark:     { bg: '#12141f', card: '#1d2030', ink: '#f2f3fa', muted: '#bcc1d8', line: '#363c55', accent: '#5454d4', accentText: '#b8b8f8', soft: '#272b40' }
  };
  function current() {
    try {
      var t = localStorage.getItem(KEY);
      return THEMES.hasOwnProperty(t) ? t : 'classic';
    } catch (e) { return 'classic'; }
  }
  function css(v) {
    var p = 'html[data-bt-theme] ';
    return ':root{--bt-bg:' + v.bg + ';--bt-card:' + v.card + ';--bt-ink:' + v.ink +
      ';--bt-muted:' + v.muted + ';--bt-line:' + v.line + ';--bt-accent:' + v.accent +
      ';--bt-accent-text:' + (v.accentText || v.accent) +
      ';--bt-soft:' + v.soft + '}' +
      p + 'body{background:var(--bt-bg)!important;color:var(--bt-ink)!important}' +
      p + 'header,' + p + '.topbar,' + p + '.backbar{background:var(--bt-card)!important;color:var(--bt-ink)!important;border-color:var(--bt-line)!important}' +
      p + '.backbar span,' + p + '.brand h1,' + p + 'h1,' + p + 'h2,' + p + 'h3,' + p + 'h4{color:var(--bt-ink)!important}' +
      p + '.panel,' + p + '.wallet,' + p + '.tool,' + p + '.card,' + p + '.sheet,' + p + '.modal-card{background:var(--bt-card)!important;color:var(--bt-ink)!important;border-color:var(--bt-line)!important}' +
      p + '.note,' + p + '.files,' + p + '.empty,' + p + '.lastat,' + p + '.cap,' + p + '.sub,' + p + '.hint,' + p + '.footnote,' + p + '.brand p,' + p + '.tool-copy span,' + p + '.wallet .number,' + p + '.fld,' + p + 'label{color:var(--bt-muted)!important}' +
      p + 'input,' + p + 'select,' + p + 'textarea{background:var(--bt-soft)!important;color:var(--bt-ink)!important;border-color:var(--bt-line)!important}' +
      p + 'input::placeholder,' + p + 'textarea::placeholder{color:var(--bt-muted)!important;opacity:1}' +
      p + 'table{color:var(--bt-ink)!important}' +
      p + 'th{background:var(--bt-soft)!important;color:var(--bt-ink)!important;border-color:var(--bt-line)!important}' +
      p + 'td{border-color:var(--bt-line)!important}' +
      p + 'details{border-color:var(--bt-line)!important}' +
      p + 'summary,' + p + 'a{color:var(--bt-accent-text)!important}' +
      p + '.tabs{background:var(--bt-soft)!important}' +
      p + '.tabs button{color:var(--bt-muted)!important;background:transparent!important}' +
      p + '.tabs button.active{background:var(--bt-accent)!important;color:#fff!important}' +
      p + '.chips button{background:var(--bt-card)!important;color:var(--bt-ink)!important;border-color:var(--bt-line)!important}' +
      p + '.chips button.active{background:var(--bt-accent)!important;border-color:var(--bt-accent)!important;color:#fff!important}' +
      p + '.upload,' + p + '.auto-btn,' + p + '.jump-btns button{background:var(--bt-accent)!important;color:#fff!important}' +
      p + '.btn,' + p + '.copy,' + p + '.backbar button{background:var(--bt-soft)!important;color:var(--bt-ink)!important;border-color:var(--bt-line)!important}' +
      p + '.btn.danger,' + p + '.del{background:var(--bt-card)!important;color:#d92d20!important;border-color:#f3c2c2!important}' +
      p + '.auto-box,' + p + '.hero .box{background:var(--bt-soft)!important;border-color:var(--bt-line)!important}' +
      p + '.auto-box .auto-title,' + p + '.hero .num,' + p + '.wallet .unique,' + p + '.wallet .label,' + p + '.saved{color:var(--bt-accent-text)!important}' +
      p + '.hero .num.gap,' + p + '.wallet .meta .gapb{color:#d92d20!important}' +
      p + '.progress{background:var(--bt-soft)!important}' +
      p + '.progress i{background:var(--bt-accent)!important}' +
      p + '.tool-icon{background:var(--bt-soft)!important}' +
      p + '.arrow{color:var(--bt-accent-text)!important}' +
      p + '.brandmark{background:var(--bt-accent)!important;color:#fff!important}' +
      p + '.intro h2{color:var(--bt-ink)!important}';
  }
  function apply(name) {
    var old = document.getElementById('bt-theme-style');
    if (old) old.remove();
    if (!THEMES[name]) {
      document.documentElement.removeAttribute('data-bt-theme');
      return;
    }
    document.documentElement.setAttribute('data-bt-theme', name);
    var s = document.createElement('style');
    s.id = 'bt-theme-style';
    s.textContent = css(THEMES[name]);
    document.head.appendChild(s);
  }
  window.btTheme = {
    current: current,
    names: Object.keys(THEMES),
    set: function (name) {
      if (!THEMES.hasOwnProperty(name)) return;
      try { localStorage.setItem(KEY, name); } catch (e) {}
      apply(name);
    }
  };
  apply(current());
})();
