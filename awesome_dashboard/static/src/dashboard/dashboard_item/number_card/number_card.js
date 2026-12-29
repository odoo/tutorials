import { Component, xml } from "@odoo/owl";

export class NumberCard extends Component {

    static template = xml`
        <span t-esc="this.props.title" />
        <h1 t-esc="this.props.value" class="text-info"></h1>
    `;
    static props = {
        title: String,
        value: Number
    };
}
