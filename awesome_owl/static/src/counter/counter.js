import {Component, useState} from "@odoo/owl";
import {Card} from "../card/card";

export class Counter extends Component {
    static template = "awesome_owl.counter";
    static Components = {Card}
    static props = {
        onChangeIncrement: {type: Function, optional: true},
        onChangeDecrement: {type: Function, optional: true}
    }

    setup() {
        this.state = useState({value: 0});
    }

    increment() {
        this.state.value++;
        if (this.props.onChangeIncrement) {
            this.props.onChangeIncrement(this.state.value)
        }
    }

    decrement() {
        this.state.value--;
        if (this.props.onChangeDecrement) {
            this.props.onChangeDecrement(this.state.value)
        }
    }
}
