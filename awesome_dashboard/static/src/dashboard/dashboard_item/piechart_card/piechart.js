import { Component, onWillStart, onWillUnmount, useEffect, useRef, xml } from "@odoo/owl";
import { loadJS } from "@web/core/assets";

export class Piechart extends Component {

    static template = xml`
     <div>
        <canvas t-ref="chart"/>
    </div>
    `;
    static props = {
        data: Object,
        onPieClick: { type: Function, optional:true }
    }
    setup() {
        this.canvasRef = useRef("chart")
        this.chart = null;
        onWillStart(async () => { await loadJS("/web/static/lib/Chart/Chart.js") });
        useEffect(() => this.renderPieChart());
        onWillUnmount(this.onWillUnmount);
    }

    onWillUnmount() {
        if (this.chart) {
            this.chart.destroy();
        }
    }
    renderPieChart() {
        if (this.chart) {
            this.chart.destroy();
        }
        this.chart = new Chart(
            this.canvasRef.el,
            {
                type: 'pie',
                data: {
                    labels: Object.keys(this.props.data),
                    datasets: [{ data: Object.values(this.props.data) }],
                },
                options: {
                    onClick: this.props.onPieClick ? this.props.onPieClick : () => {}
                }
            });
    }


}
