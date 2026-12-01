import { Component, useProps, types as t } from "@odoo/owl";
import { useChart } from "./use_chart";
import { getColor } from "@web/core/colors/colors";
import { cookie } from "@web/core/browser/cookie";

const SIZE_COLORS = {
    s: "#36A2EB",
    m: "#FF6384",
    l: "#4BC0C0",
    xl: "#FF9F40",
    xxl: "#9C6DF4",
};

function generateColors(count) {
    return Array.from({ length: count }, (_, i) => {
        const hue = Math.round((i * 137.508) / count);
        return `hsl(${hue}, 70%, 60%)`;
    });
}

export class PieChart extends Component {
    static template = "awesome_dashboard.PieChart";

    props = useProps({
        label: t.string(),
        data: t.object(),
    });

    canvasRef = useChart(() => {
        //const colorScheme = cookie.get("color_scheme");
        const keys = Object.keys(this.props.data);
        const data = Object.values(this.props.data);
        //const colors = keys.map((_, index) => getColor(index, colorScheme));
        //const colors = keys.map((key)=>SIZE_COLORS[key]);
        const colors = generateColors(keys.length);
        return {
            type: "pie",
            data: {
                labels: keys,
                datasets: [
                    {
                        label: this.props.label,
                        data: data,
                        backgroundColor: colors,
                    },
                ],
            },
            options: {
                maintainAspectRatio: false,
            },
        };
    });
}
