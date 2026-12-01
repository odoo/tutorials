import { Component, xml, types as t, useProps } from "@odoo/owl"

export class DashboardItem extends Component{
    static template = xml`
        <div class="card m-2 border-dark"  t-attf-style="width: {{18*this.props.size}}rem">
            <div class="card-body">
                <t t-call-slot="default"/>
            </div>
        </div>
    `

    props = useProps({
        size: t.number().optional(1),
    })
}
