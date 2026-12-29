import { Component, xml } from "@odoo/owl";

export class DashboardItem extends Component {
    static template = xml`
        <div class="card border bg-white p-2 m-2" t-attf-style="min-width: {{ 18 * props.size }}rem;">
            <div class="card-body d-flex flex-column align-items-center">
                <t t-slot="default"/>
            </div>
        </div>
    `;

    static props = {
        size: { default: 1 },
        slots: { type: Object, optional: true },
    };
}