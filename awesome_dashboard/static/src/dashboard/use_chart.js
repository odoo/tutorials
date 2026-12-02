import { onWillStart, signal, useEffect } from "@odoo/owl";
import { loadJS } from "@web/core/assets";

/**
 * Manages a Chart.js chart: loads Chart.js before the first render, creates the
 * chart once the canvas exists, and recreates it when anything read by
 * `descFn` changes (destroying the previous instance each time).
 *
 * @param {() => object} descFn returns the Chart.js configuration
 * @returns the ref to bind on the canvas with t-ref
 */
export function useChart(descFn) {
    const ref = signal.ref();

    onWillStart(() => loadJS("/web/static/lib/Chart/Chart.js"));

    useEffect(() => {
        const canvas = ref();
        if (!canvas) {
            return;
        }
        const chart = new Chart(canvas, descFn());
        return () => chart.destroy();
    });

    return ref;
}
