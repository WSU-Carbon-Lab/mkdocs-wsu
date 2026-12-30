// Small-angle X-ray scattering of a sphere, computed as the reader changes its
// radius: same model as internal/curve.py
const sphereFigure = document.getElementById("sphere-figure");
if (sphereFigure) {
	const svg = sphereFigure.querySelector("svg");
	const slider = sphereFigure.querySelector("input");
	const output = sphereFigure.querySelector("output");

	const Q = [0.004, 0.5]; // inverse angstrom
	const DECADES = 6;
	const SAMPLES = 420;
	const MARGIN = { top: 10, right: 6, bottom: 44, left: 42 };

	const formFactor = (x) =>
		((3 * (Math.sin(x) - x * Math.cos(x))) / x ** 3) ** 2;

	// averaged over a 6 % spread of radii, which rounds off the minima as it
	// does for a real sample
	const SPREAD = Array.from({ length: 31 }, (_, i) => {
		const z = (i - 15) / 5;
		const size = 1 + 0.06 * z;
		return { size, weight: Math.exp((-z * z) / 2) * size ** 6 };
	});
	const TOTAL = SPREAD.reduce((sum, s) => sum + s.weight, 0);
	const intensity = (q, radius) =>
		SPREAD.reduce(
			(sum, s) => sum + s.weight * formFactor(q * radius * s.size),
			0,
		) / TOTAL;

	const qAt = (t) => Q[0] * (Q[1] / Q[0]) ** t;
	const samples = Array.from({ length: SAMPLES + 1 }, (_, i) =>
		qAt(i / SAMPLES),
	);
	const firstMinimum = (radius) => {
		const values = samples.map((q) => intensity(q, radius));
		return samples[
			values.findIndex(
				(v, i) => i > 0 && v < values[i - 1] && v < values[i + 1],
			)
		];
	};

	// "10^-2" is written with an actual exponent
	const write = (el, text) => {
		el.replaceChildren();
		for (const [i, part] of text.split(/\^(-?\d+)/).entries()) {
			const span = document.createElementNS(el.namespaceURI, "tspan");
			span.textContent = part;
			if (i % 2 === 1) {
				span.setAttribute("dy", "-0.45em");
				span.setAttribute("font-size", "0.8em");
			} else if (i > 0) {
				span.setAttribute("dy", "0.36em");
			}
			el.append(span);
		}
	};

	const draw = (name, attributes, text) => {
		const el = document.createElementNS("http://www.w3.org/2000/svg", name);
		for (const [key, value] of Object.entries(attributes)) {
			el.setAttribute(key, value);
		}
		if (text) {
			write(el, text);
		}
		svg.append(el);
		return el;
	};

	let plot;
	let hovered = null; // position of the pointer along the x axis, from 0 to 1

	const layout = () => {
		const width = svg.clientWidth;
		const height = svg.clientHeight;
		const right = width - MARGIN.right;
		const bottom = height - MARGIN.bottom;
		const x = (q) =>
			MARGIN.left +
			(Math.log(q / Q[0]) / Math.log(Q[1] / Q[0])) * (right - MARGIN.left);
		const y = (i) =>
			MARGIN.top + (-Math.log10(i) / DECADES) * (bottom - MARGIN.top);

		svg.replaceChildren();
		for (let d = 0; d <= DECADES; d += 2) {
			const at = y(10 ** -d);
			draw("line", {
				class: "grid",
				x1: MARGIN.left,
				x2: right,
				y1: at,
				y2: at,
			});
			const label = d === 0 ? "1" : `10^-${d}`;
			draw(
				"text",
				{ x: MARGIN.left - 8, y: at + 4, "text-anchor": "end" },
				label,
			);
		}
		for (const q of [0.01, 0.1]) {
			draw("line", {
				class: "axis",
				x1: x(q),
				x2: x(q),
				y1: bottom,
				y2: bottom + 5,
			});
			draw(
				"text",
				{ x: x(q), y: bottom + 19, "text-anchor": "middle" },
				`${q}`,
			);
		}
		draw("line", {
			class: "axis",
			x1: MARGIN.left,
			x2: right,
			y1: bottom,
			y2: bottom,
		});
		draw(
			"text",
			{ x: right, y: bottom + 37, "text-anchor": "end" },
			"Scattering vector q (Å^-1)",
		);

		// the empty corner below the curve
		const unit = Math.min(right - MARGIN.left, bottom - MARGIN.top) / 560;
		const center = {
			x: MARGIN.left + 150 * unit + 14,
			y: bottom - 150 * unit - 14,
		};
		plot = {
			x,
			y,
			unit,
			center,
			right,
			bottom,
			sphere: draw("circle", { class: "sphere", cx: center.x, cy: center.y }),
			radius: draw("line", {
				class: "radius",
				x1: center.x,
				y1: center.y,
				y2: center.y,
			}),
			rule: draw("line", { class: "rule", y2: bottom }),
			curve: draw("path", { class: "curve" }),
			dot: draw("circle", { class: "dot", r: 5 }),
			title: draw("text", {
				class: "value",
				x: right,
				y: MARGIN.top + 20,
				"text-anchor": "end",
			}),
			detail: draw("text", {
				x: right,
				y: MARGIN.top + 39,
				"text-anchor": "end",
			}),
		};
	};

	const update = () => {
		const radius = slider.valueAsNumber;
		const { x, y, unit, center, bottom } = plot;
		const points = [];
		for (const q of samples) {
			const at = y(intensity(q, radius));
			points.push(`${x(q).toFixed(1)},${Math.min(at, bottom).toFixed(1)}`);
			if (at > bottom) {
				break;
			}
		}
		plot.curve.setAttribute("d", `M${points.join("L")}`);
		plot.sphere.setAttribute("r", radius * unit);
		plot.radius.setAttribute("x2", center.x + radius * unit);

		const q = hovered === null ? firstMinimum(radius) : qAt(hovered);
		const value = intensity(q, radius);
		const at = Math.min(y(value), bottom);
		for (const [el, names] of [
			[plot.rule, ["x1", "x2"]],
			[plot.dot, ["cx"]],
		]) {
			for (const name of names) {
				el.setAttribute(name, x(q));
			}
		}
		plot.rule.setAttribute("y1", at);
		plot.dot.setAttribute("cy", at);
		write(plot.title, `q = ${q.toFixed(3)} Å^-1`);
		const exponent = Math.floor(Math.log10(value));
		const mantissa = (value / 10 ** exponent).toFixed(1);
		write(
			plot.detail,
			hovered === null
				? "first minimum"
				: `intensity ${exponent < -1 ? `${mantissa} × 10^${exponent}` : value.toFixed(2)}`,
		);

		output.textContent = `${radius} Å`;
		const { min, max } = slider;
		slider.style.setProperty(
			"--progress",
			`${((radius - min) / (max - min)) * 100}%`,
		);
	};

	slider.addEventListener("input", update);
	svg.addEventListener("pointermove", (event) => {
		const at = event.clientX - svg.getBoundingClientRect().left;
		const t = (at - MARGIN.left) / (plot.right - MARGIN.left);
		hovered = Math.min(Math.max(t, 0), 1);
		update();
	});
	svg.addEventListener("pointerleave", () => {
		hovered = null;
		update();
	});
	new ResizeObserver(() => {
		layout();
		update();
	}).observe(svg);
}
