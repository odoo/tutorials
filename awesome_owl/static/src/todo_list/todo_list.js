import { Component, useState, useRef } from "@odoo/owl";
import { TodoItem } from "../todo_item/todo_item";

export class TodoList extends Component {
    static template = `awesome_owl.TodoList`;
    static components = { TodoItem };
    static props = {};

    setup() {
        this.todos = useState([]);
        this.currentId = 0;
        this.inputRef = useRef('todoInput')
    }
    addTodo() {
        const description = this.inputRef.el.value.trim();
        if (!description) {
            return
        }
        this.todos.push({ id: this.currentId++, description, isCompleted: false })
        this.inputRef.el.value = '';
    }
    toggleState(id) {
        const todo = this.todos.find((todo) => todo.id == id);
        if (todo) {
            todo.isCompleted = !todo.isCompleted;
        }
    }
    removeTodo(id) {
        const index = this.todos.findIndex((todo) => todo.id === id);
        if (index !== -1) {
            this.todos.splice(index, 1);
        }
    }
}
