// Remember the last page, for the "Continue" button of the landing page. It
// stays in the browser of the reader.
const lastPageKey = `last-page:${base_url}`;
const homeContinue = document.getElementById("home-continue");

if (!document.getElementById("home")) {
	localStorage.setItem(lastPageKey, location.pathname);
} else if (homeContinue) {
	const start = document.getElementById("home-start");
	const last = localStorage.getItem(lastPageKey);
	// the page may have been moved or removed since
	const link = [
		...document.getElementById("home-pages").content.querySelectorAll("a"),
	].find((a) => new URL(a.getAttribute("href"), location).pathname === last);
	if (link && last !== start.pathname) {
		homeContinue.href = last;
		homeContinue.append(link.textContent);
		homeContinue.hidden = false;
		start.classList.replace("primary", "secondary");
	}
}
