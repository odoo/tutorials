import {Component, useState} from "@odoo/owl";
import {TodoItem} from "../todoitem/todoitem"
import {useAutofocus} from "../utils";

export class TodoList extends Component {
    static template = "awesome_owl.todolist";
    static components = {TodoItem}

    setup() {
        this.nextId = 1;
        this.todos = useState([])
        useAutofocus("todoInput")
    }

    addTodo(ev) {
        if (ev.keyCode === 13 && ev.target.value.trim() !== "") {
            this.todos.push({
                id: this.nextId++, description: ev.target.value.trim(), isCompleted: false
            })
            ev.target.value = ""
        }
    }

    toggleTodo(todoId) {
        const todo = this.todos.find((t) => t.id === todoId)
        if (todo) {
            todo.isCompleted = !todo.isCompleted
        }
    }

    removeTodo(todoId) {
        const todo = this.todos.findIndex((ele) => ele.id === todoId)
        if (todo >= 0) {
            this.todos.splice(todo, 1);
        }
    }
}
