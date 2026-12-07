default inventory = []

default items = {
    "map": {
        "name": "A map of Spain",
        "src": "images/Other/map_sp.png"
    }
}

screen inventory_panel():
    default expanded = False
    vbox:
        xalign 0.98
        yalign 0.04
        spacing 8
        textbutton ("Close" if expanded else "Items"):
            action ToggleScreenVariable("expanded")
        if expanded:
            frame:
                vbox:
                    spacing 6
                    if inventory:
                        for item_id in inventory:
                            textbutton items[item_id]["name"]:
                                action Show("item_preview", item_id=item_id)
                    else:
                        text "Nothing"

screen item_preview(item_id):
    modal True

    frame:
        align (0.5, 0.5)
        padding (24, 24)

        vbox:
            spacing 12
            text items[item_id]["name"]
            add items[item_id]["src"] xysize (360, 360) fit "contain"
            textbutton "Close" action Hide("item_preview")