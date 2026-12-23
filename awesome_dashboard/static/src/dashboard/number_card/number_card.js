import { Component, xml, useProps, t } from "@odoo/owl";

export class NumberCard extends Component {
    static template = xml`
    <t t-out="this.props.title"/>
    <div class="fs-1 fw-bold text-success text-center">
        <t t-out="this.props.value"/>
    </div>
    `;

    props = useProps({ title: t.string(), value: t.number() });
}