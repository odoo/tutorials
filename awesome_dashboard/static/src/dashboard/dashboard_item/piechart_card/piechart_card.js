import { Component, xml } from "@odoo/owl";
import { Piechart } from "./piechart";
import { useService } from "@web/core/utils/hooks";

export class PieChartCard extends Component {

    static template = xml`
    <div class="mb-5">
        <span t-esc="this.props.title" />
        <Piechart data="this.props.data" onPieClick.bind="this.onPieClick" />
    </div>
    `;
    static props = {
        title: String,
        data: Object
    };
    static components = { Piechart }

    setup() {
        this.action = useService("action");
    }
    onPieClick(_, elements) {
        if (elements.length > 0) {
            const size = Object.keys(this.props.data)[elements[0].index].toUpperCase();
            // for now add temp action we can add domain accordingly for filter!
            this.action.doAction({
                type: "ir.actions.act_window",
                name: `Orders of Size '${size}'`,
                res_model: "crm.lead",
                views: [
                    [false, "list"],
                    [false, "form"]
                ],
            });
        }
    }
}
