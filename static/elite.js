// Counter Animation
const counters = document.querySelectorAll(".counter");
counters.forEach(counter => {
    const update = () => {
        const target = +counter.getAttribute("data-target");
        const count = +counter.innerText;
        const increment = target / 200;

        if (count < target) {
            counter.innerText = Math.ceil(count + increment);
            setTimeout(update, 10);
        } else {
            counter.innerText = target;
        }
    };
    update();
});

// Scroll Reveal
ScrollReveal().reveal('.feature-card', { delay: 200, distance: '50px', origin: 'bottom' });
ScrollReveal().reveal('.stat', { delay: 200, distance: '50px', origin: 'top' });

// Theme Toggle
const toggle = document.getElementById("themeToggle");
toggle.addEventListener("click", () => {
    document.body.classList.toggle("light-mode");
});