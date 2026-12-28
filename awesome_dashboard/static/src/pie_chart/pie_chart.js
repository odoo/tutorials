import {Component, onMounted, onWillStart, onWillUnmount, useRef} from "@odoo/owl"
import {loadJS} from "@web/core/assets";

export class PieChart extends Component {
    static template = "awesome_dashboard.PieChart";
    static props = {
        data: Object,
        label: {type: String, optional: true},
        onPieClick: {type: Function, optional: true}
    }

    setup() {
        this.chart = null;
        this.canvasRef = useRef("canvas");

        onWillStart(async () => {
            await loadJS("/web/static/lib/Chart/Chart.js");
        });

        onMounted(() => {
            this.renderChart();
        });

        onWillUnmount(() => {
            if (this.chart) {
                this.chart.destroy();
            }
        });
    }

    renderChart() {
        const labels = Object.keys(this.props.data)
        const values = Object.values(this.props.data)
        const config = {
            type: "doughnut",
            data: {
                labels: labels,
                datasets: [
                    {
                        data: values,
                        backgroundColor: [
                            "#FF6384",
                            "#36A2EB",
                            "#FFCE56",
                            "#4BC0C0",
                            "#9966FF",
                        ],
                        label: this.props.label,
                    },
                ],
            },
            options: {
                onClick: (event, elements) => {
                    if (elements.length > 0 && this.props.onPieClick) {
                        const index = elements[0].index;
                        const clickedLabel = labels[index]
                        this.props.onPieClick(clickedLabel)
                    }
                }
            }
        };
        this.chart = new Chart(this.canvasRef.el, config);
    }
}
