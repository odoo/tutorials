import { Component, markup, useState } from "@odoo/owl";
import { Counter } from "./counter/counter";
import { Card } from "./card/card";
import { TodoList } from "./todo_list/todo_list";

export class Playground extends Component {
    static template = "awesome_owl.playground";

    setup() {
        this.html = markup("<div style='color:DodgerBlue;'>This is with markup</div>")
        this.plain = "<div style='color:blue;'>This is without markup</div>"
        this.sum = useState({value: 2})
    }

    updateSum(){
        this.sum.value++;
    }

    static components = { Counter, Card, TodoList };
}
