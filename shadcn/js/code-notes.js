// Turn `# (1)` comments into markers that point to the list following the code
document.querySelectorAll("article .codehilite + ol").forEach((list, index) => {
	const code = list.previousElementSibling;
	const notes = list.children;
	let found = false;

	for (const comment of code.querySelectorAll(".c1, .c, .cm")) {
		const match = comment.textContent.match(/^(?:#|\/\/|%|--)\s*\((\d+)\)!?\s*$/);
		const note = match && notes[Number(match[1]) - 1];
		if (!note) {
			continue;
		}
		found = true;
		note.id = `code-note-${index}-${match[1]}`;
		const marker = document.createElement("a");
		marker.className = "code-note";
		marker.href = `#${note.id}`;
		marker.dataset.note = match[1];
		marker.setAttribute("aria-label", `Note ${match[1]}`);
		comment.replaceWith(marker);
	}

	if (found) {
		list.classList.add("code-notes");
	}
});
