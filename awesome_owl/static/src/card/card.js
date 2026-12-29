import { Component, useState } from "@odoo/owl";

export class Card extends Component {
    static template = "awesome_owl.card";
    static props = {
        title: { type: String },
        slots: { type: Object, optional: true }
    }
    setup() {
        this.state = useState({ iscollapsed: false })
    }
    toggleMinimize() {
        this.state.iscollapsed = !this.state.iscollapsed;
    }
}
