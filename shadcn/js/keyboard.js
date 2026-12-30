// The anchors of the code lines are empty: they stay valid as link targets,
// but neither the keyboard nor screen readers should stop on each of them
for (const anchor of document.querySelectorAll('a[id^="__codelineno"]')) {
	anchor.tabIndex = -1;
	anchor.setAttribute("aria-hidden", "true");
}

// Whatever scrolls horizontally must be reachable with the keyboard. It waits
// for the page to be loaded, since equations are rendered by a deferred script
window.addEventListener("load", () => {
	const selector = ".table-wrapper, .katex-display, .codehilite, pre";
	for (const el of document.querySelectorAll(`article :is(${selector})`)) {
		if (el.clientWidth > 0 && el.scrollWidth > el.clientWidth) {
			el.tabIndex = 0;
		}
	}
});
