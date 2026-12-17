// Archivault site tracking (shared by all pages).
// Sends these events to Google Analytics (G-6RZTG7N08D):
//   demo_click            a click on a demo booking link
//   phone_click           a tap on a phone number link (tel:)
//   email_click           a tap on an email link (mailto:)
//   whatsapp_click        a tap on a WhatsApp link (wa.me)
//   onboarding_start      the onboarding page opens
//   onboarding_complete   the onboarding form sends well
//   form_submit           any form on the site sends (with the form id)
// Each event carries page_path, so Reports > Engagement shows
// which page brought the click.
(function () {
  var sent = {};
  function send(name, params) {
    if (typeof window.gtag !== 'function') return;
    params = params || {};
    params.page_path = location.pathname;
    var key = name + JSON.stringify(params);
    if (sent[key]) return;
    sent[key] = true;
    window.gtag('event', name, params);
  }

  // Demo clicks: the booking link is a Google Calendar link.
  document.querySelectorAll('a[href*="calendar.app.google"]').forEach(function (a) {
    a.addEventListener('click', function () {
      send('demo_click', { link_text: (a.textContent || '').trim() });
    });
  });

  // Phone taps: any tel: link.
  document.querySelectorAll('a[href^="tel:"]').forEach(function (a) {
    a.addEventListener('click', function () {
      send('phone_click', {});
    });
  });

  // Email taps: any mailto: link.
  document.querySelectorAll('a[href^="mailto:"]').forEach(function (a) {
    a.addEventListener('click', function () {
      send('email_click', {});
    });
  });

  // WhatsApp taps: any wa.me link (floating button and in-page links).
  document.querySelectorAll('a[href*="wa.me"]').forEach(function (a) {
    a.addEventListener('click', function () {
      send('whatsapp_click', {});
    });
  });

  // Onboarding start: opening the onboarding page. The path part
  // stops a page called /onboarding-guide from counting.
  if (/\/onboarding\/?$/.test(location.pathname) || /\/onboarding\.html$/.test(location.pathname)) {
    send('onboarding_start', {});
  }

  // Form sends: any <form> on any page. Schools and universities
  // using the form count the same way.
  document.querySelectorAll('form').forEach(function (f) {
    f.addEventListener('submit', function () {
      send('form_submit', { form_id: f.id || f.getAttribute('name') || 'form' });
    });
  });

  // Onboarding finish: the page code calls avCompleteOnboarding()
  // after Formspree answers OK. It sends the finish event and a
  // form_submit event for the onboarding form.
  window.avCompleteOnboarding = function () {
    send('onboarding_complete', {});
    send('form_submit', { form_id: 'onboarding' });
  };
})();
