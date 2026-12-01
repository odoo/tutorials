import { onWillDestroy, onWillStart, Plugin, signal } from "@odoo/owl";
import { services } from "@web/core/services";
import { rpc } from "@web/core/network/rpc";

export class ReportingPlugin extends Plugin{

    stats = signal(null);

    async loadData(){
        const data = await rpc("/awesome_dashboard/statistics",{}, {cache:true});
        this.stats.set(data)
    }

    setup(){
        this.loadData();
        const id= setInterval(()=>this.loadData(), 600*1000);
        onWillDestroy(()=>clearInterval(id))
    }
}

services.add(ReportingPlugin);
