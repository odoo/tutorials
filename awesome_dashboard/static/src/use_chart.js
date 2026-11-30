import { signal, onWillStart, useEffect } from "@odoo/owl";
import { loadJS } from "@web/core/assets";

export function useChart(descFn) {
    const ref = signal.ref()
    let chart = null

    onWillStart(() => loadJS("/web/static/lib/Chart/Chart.js"))

    useEffect(() => {
        const canvas = ref();
        if (canvas) {
            chart = descFn(canvas);
            return () => chart.destroy();
        }
    });

    return ref
}