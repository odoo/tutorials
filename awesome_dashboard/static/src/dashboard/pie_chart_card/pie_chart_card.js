import { Component, xml, useProps, t } from "@odoo/owl";
import { PieChart } from "../pie_chart";

export class PieChartCard extends Component {
    static components = { PieChart }
    static template = xml`
    <t t-out="this.props.title"/>
    <div class="fs-1 fw-bold text-success text-center">
        <PieChart data="this.props.values" label="''"/>
    </div>
    `;

    props = useProps({ title: t.string(), values: t.object() });
}