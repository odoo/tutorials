import {
    Component,
    onMounted,
    onPatched,
    onWillStart,
    onWillUnmount,
    signal,
    t,
    useProps,
} from "@odoo/owl";
import { loadJS } from "@web/core/assets";

const SIZE_COLORS = {
    s: "#36A2EB",
    m: "#FF6384",
    l: "#4BC0C0",
    xl: "#FF9F40",
    xxl: "#9C6DF4",
};

export class PieChart extends Component {
    static template = "awesome_dashboard.PieChart";

    props = useProps({
        label: t.string(),
        data: t.object(),
    });
    canvasRef = signal.ref();
    chart = null;

    setup() {
        onWillStart(() => loadJS("/web/static/lib/Chart/Chart.js"));
        onMounted(() => this.drawChart());
        onPatched(() => this.drawChart());
        onWillUnmount(() => this.destroyChart());
    }

    destroyChart() {
        if (this.chart) {
            this.chart.destroy();
            this.chart = null;
        }
    }

    drawChart() {
        this.destroyChart();
        const canvas = this.canvasRef();
        if (canvas) {
            this.chart = this.renderChart(canvas);
        }
    }

    renderChart(canvas) {
        const keys = Object.keys(this.props.data);
        const data = Object.values(this.props.data);
        const color = keys.map((key) => SIZE_COLORS[key]);
        return new Chart(canvas, {
            type: "pie",
            data: {
                labels: keys,
                datasets: [
                    {
                        label: this.props.label,
                        data: data,
                        backgroundColor: color,
                    },
                ],
            },
        });
    }
}
