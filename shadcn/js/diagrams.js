// Draw the mermaid blocks. The library is heavy, so this script is only added
// to the pages that have a diagram.
(() => {
	const blocks = [...document.querySelectorAll("article pre.mermaid")];
	const library = document.currentScript?.dataset.library;
	if (blocks.length === 0 || !library) {
		return;
	}

	// `\n` is a common way to break lines in labels
	const sources = blocks.map((block) =>
		block.textContent.replaceAll("\\n", "<br/>"),
	);

	// resolve a theme color (oklch) to something mermaid can parse
	const canvas = document.createElement("canvas");
	canvas.width = canvas.height = 1;
	const context = canvas.getContext("2d", { willReadFrequently: true });
	const color = (name, over = "--card") => {
		const styles = getComputedStyle(document.documentElement);
		for (const variable of [over, name]) {
			context.fillStyle = styles.getPropertyValue(variable);
			context.fillRect(0, 0, 1, 1);
		}
		const [r, g, b] = context.getImageData(0, 0, 1, 1).data;
		return `rgb(${r}, ${g}, ${b})`;
	};

	const draw = async () => {
		const dark = document.documentElement.classList.contains("dark");
		mermaid.initialize({
			startOnLoad: false,
			theme: "base",
			fontFamily: "Geist, sans-serif",
			themeVariables: {
				darkMode: dark,
				background: color("--card"),
				primaryColor: color("--background"),
				primaryTextColor: color("--foreground"),
				primaryBorderColor: color("--link"),
				secondaryColor: color("--muted"),
				tertiaryColor: color("--card"),
				lineColor: color("--muted-foreground"),
				textColor: color("--foreground"),
				edgeLabelBackground: color("--card"),
				fontSize: "15px",
			},
		});
		for (const [i, block] of blocks.entries()) {
			try {
				const { svg } = await mermaid.render(`diagram-${i}`, sources[i]);
				block.innerHTML = svg;
				// keep the text readable on small screens: scroll, do not shrink
				const drawing = block.querySelector("svg");
				if (!drawing.hasAttribute("aria-labelledby")) {
					drawing.setAttribute("aria-label", "Diagram");
				}
				const { width } = drawing.viewBox.baseVal;
				drawing.style.minWidth = `${Math.min(width, 600)}px`;
				if (block.scrollWidth > block.clientWidth) {
					block.tabIndex = 0;
				}
			} catch (err) {
				console.warn("Could not draw the diagram", err);
				block.textContent = sources[i];
			}
			delete block.dataset.state;
		}
	};

	for (const block of blocks) {
		block.dataset.state = "loading";
	}

	const script = document.createElement("script");
	script.src = library;
	script.onerror = () => {
		for (const block of blocks) {
			delete block.dataset.state;
		}
	};
	script.onload = async () => {
		// labels are measured, so the font has to be there first
		await document.fonts.load("15px Geist");
		await draw();
		let wasDark = document.documentElement.classList.contains("dark");
		new MutationObserver(() => {
			const isDark = document.documentElement.classList.contains("dark");
			if (isDark !== wasDark) {
				wasDark = isDark;
				draw();
			}
		}).observe(document.documentElement, {
			attributes: true,
			attributeFilter: ["class"],
		});
	};
	document.head.appendChild(script);
})();
