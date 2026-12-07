import { Component,useState } from "@odoo/owl";

export class Counter extends Component{
    static template = "awesome_owl.counter"

    static props = {
        onChange:{type:Function,optional:true},
        onchange:{type:Function,optional:true}
    }

    setup(){
        this.state = useState({value:0});

    }
    increment(){
        this.state.value++;
        if(this.props.onChange){
            this.props.onChange();
        }
    }

    decrement(){
        debugger
        this.state.value--;
        if(this.state.value < 0){
            this.state.value = 0;
        }
         if(this.props.onchange){
            this.props.onchange();
        }
    }
}
