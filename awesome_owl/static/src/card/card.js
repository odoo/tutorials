import { Component, useState } from '@odoo/owl'


export class Card extends Component {
    static template = 'awesome_owl.Card'
    static props = {
        title: String,
        slots: {
            type: Object,
            optional: true,
        }
    };

    setup() {
        this.state = useState({ display: true });
    }
    toggleCardDisplay() {
        this.state.display = !this.state.display;
    }
}