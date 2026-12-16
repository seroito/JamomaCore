{
	"patcher": {
		"fileversion": 1,
		"rect": [
			100.0,
			100.0,
			880.0,
			540.0
		],
		"bglocked": 0,
		"openinpresentation": 0,
		"default_fontsize": 13.0,
		"default_fontface": 0,
		"default_fontname": "Arial",
		"gridonopen": 0,
		"gridsize": [
			5.0,
			5.0
		],
		"gridsnaponopen": 0,
		"toolbarvisible": 1,
		"boxanimatetime": 200,
		"imprint": 0,
		"boxes": [
			{
				"box": {
					"id": "obj-1",
					"maxclass": "bpatcher",
					"patching_rect": [
						0.0,
						0.0,
						600.0,
						84.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"args": [
						"@name",
						"wacom",
						"@description",
						"Read",
						"a",
						"Wacom",
						"tablet:",
						"position,",
						"pressure,",
						"tilt",
						"and",
						"buttons"
					],
					"bgmode": 1,
					"name": "jcom.maxhelpui.maxpat",
					"varname": "maxhelpui"
				}
			},
			{
				"box": {
					"id": "obj-2",
					"maxclass": "comment",
					"patching_rect": [
						20.0,
						96.0,
						820.0,
						36.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "For Windows. Install Wacom's driver for your tablet first; without it the object loads and says so in the Max Console. The module jmod.wacom uses this object.",
					"linecount": 2,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "comment",
					"patching_rect": [
						20.0,
						146.0,
						300.0,
						24.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Start and stop",
					"fontsize": 16.0,
					"fontname": "Arial"
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "comment",
					"patching_rect": [
						440.0,
						146.0,
						300.0,
						24.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Settings",
					"fontsize": 16.0,
					"fontname": "Arial"
				}
			},
			{
				"box": {
					"id": "obj-5",
					"maxclass": "message",
					"patching_rect": [
						20.0,
						180.0,
						45.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "menu",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-6",
					"maxclass": "comment",
					"patching_rect": [
						95.0,
						181.0,
						320.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "1. Fill the menu below with the connected tablets",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "message",
					"patching_rect": [
						20.0,
						211.0,
						45.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "poll",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-8",
					"maxclass": "comment",
					"patching_rect": [
						95.0,
						212.0,
						320.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "2. Read every point of the pen",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-9",
					"maxclass": "message",
					"patching_rect": [
						20.0,
						242.0,
						60.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "poll 50",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "comment",
					"patching_rect": [
						95.0,
						243.0,
						320.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "or only the newest values every 50 ms",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "message",
					"patching_rect": [
						20.0,
						273.0,
						55.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "nopoll",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "comment",
					"patching_rect": [
						95.0,
						274.0,
						320.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Stop and let go of the tablet",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-13",
					"maxclass": "message",
					"patching_rect": [
						20.0,
						304.0,
						60.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "getinfo",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-14",
					"maxclass": "comment",
					"patching_rect": [
						95.0,
						305.0,
						320.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Tablets and their ranges, in the Max Console",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-15",
					"maxclass": "message",
					"patching_rect": [
						440.0,
						180.0,
						75.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "xyrange 0",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-16",
					"maxclass": "comment",
					"patching_rect": [
						535.0,
						181.0,
						305.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Position in steps of the tablet",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-17",
					"maxclass": "message",
					"patching_rect": [
						440.0,
						211.0,
						75.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "xyrange 1",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-18",
					"maxclass": "comment",
					"patching_rect": [
						535.0,
						212.0,
						305.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Position from 0 to 1",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-19",
					"maxclass": "message",
					"patching_rect": [
						440.0,
						242.0,
						85.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "nopointer 1",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-20",
					"maxclass": "comment",
					"patching_rect": [
						535.0,
						243.0,
						305.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "The pen does not move the mouse pointer",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-21",
					"maxclass": "message",
					"patching_rect": [
						440.0,
						273.0,
						85.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "nopointer 0",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-22",
					"maxclass": "comment",
					"patching_rect": [
						535.0,
						274.0,
						305.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "The pen moves the mouse pointer",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-23",
					"maxclass": "message",
					"patching_rect": [
						440.0,
						304.0,
						60.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "bgrd 1",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-24",
					"maxclass": "comment",
					"patching_rect": [
						535.0,
						305.0,
						305.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Read also while another program is in front",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-25",
					"maxclass": "newobj",
					"patching_rect": [
						20.0,
						355.0,
						830.0,
						23.0
					],
					"numinlets": 1,
					"numoutlets": 10,
					"text": "wacom",
					"outlettype": [
						"",
						"int",
						"",
						"int",
						"int",
						"int",
						"int",
						"int",
						"",
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-26",
					"maxclass": "message",
					"patching_rect": [
						20.0,
						410.0,
						84.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-27",
					"maxclass": "comment",
					"patching_rect": [
						20.0,
						436.0,
						90.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "position x, y",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-28",
					"maxclass": "message",
					"patching_rect": [
						110.0,
						410.0,
						84.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-29",
					"maxclass": "comment",
					"patching_rect": [
						110.0,
						436.0,
						90.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "pressure",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-30",
					"maxclass": "message",
					"patching_rect": [
						200.0,
						410.0,
						84.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-31",
					"maxclass": "comment",
					"patching_rect": [
						200.0,
						436.0,
						90.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "tilt x, y",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-32",
					"maxclass": "message",
					"patching_rect": [
						290.0,
						410.0,
						84.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-33",
					"maxclass": "comment",
					"patching_rect": [
						290.0,
						436.0,
						90.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "buttons",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-34",
					"maxclass": "message",
					"patching_rect": [
						380.0,
						410.0,
						84.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-35",
					"maxclass": "comment",
					"patching_rect": [
						380.0,
						436.0,
						90.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "rotation",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-36",
					"maxclass": "message",
					"patching_rect": [
						470.0,
						410.0,
						84.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-37",
					"maxclass": "comment",
					"patching_rect": [
						470.0,
						436.0,
						90.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "height (z)",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-38",
					"maxclass": "message",
					"patching_rect": [
						560.0,
						410.0,
						84.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-39",
					"maxclass": "comment",
					"patching_rect": [
						560.0,
						436.0,
						90.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "wheel",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-40",
					"maxclass": "message",
					"patching_rect": [
						650.0,
						410.0,
						84.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-41",
					"maxclass": "comment",
					"patching_rect": [
						650.0,
						436.0,
						90.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "device ID",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-42",
					"maxclass": "message",
					"patching_rect": [
						740.0,
						410.0,
						84.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "",
					"outlettype": [
						""
					],
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-43",
					"maxclass": "comment",
					"patching_rect": [
						740.0,
						436.0,
						90.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "tool near",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-44",
					"maxclass": "umenu",
					"patching_rect": [
						630.0,
						480.0,
						220.0,
						23.0
					],
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": [
						"int",
						"",
						""
					],
					"items": [],
					"parameter_enable": 0,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-45",
					"maxclass": "comment",
					"patching_rect": [
						440.0,
						481.0,
						185.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "3. Choose what to listen to",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-46",
					"maxclass": "comment",
					"patching_rect": [
						20.0,
						481.0,
						400.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Pressure, rotation: 0 to 65535; tilt: 512 per degree.",
					"linecount": 1,
					"fontname": "Arial",
					"fontsize": 13.0
				}
			}
		],
		"lines": [
			{
				"patchline": {
					"source": [
						"obj-5",
						0
					],
					"destination": [
						"obj-25",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-25",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-9",
						0
					],
					"destination": [
						"obj-25",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-11",
						0
					],
					"destination": [
						"obj-25",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-13",
						0
					],
					"destination": [
						"obj-25",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-15",
						0
					],
					"destination": [
						"obj-25",
						0
					],
					"midpoints": [
						449.5,
						206.0,
						425.0,
						206.0,
						425.0,
						345.0,
						29.5,
						345.0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-17",
						0
					],
					"destination": [
						"obj-25",
						0
					],
					"midpoints": [
						449.5,
						237.0,
						425.0,
						237.0,
						425.0,
						345.0,
						29.5,
						345.0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-19",
						0
					],
					"destination": [
						"obj-25",
						0
					],
					"midpoints": [
						449.5,
						268.0,
						425.0,
						268.0,
						425.0,
						345.0,
						29.5,
						345.0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-21",
						0
					],
					"destination": [
						"obj-25",
						0
					],
					"midpoints": [
						449.5,
						299.0,
						425.0,
						299.0,
						425.0,
						345.0,
						29.5,
						345.0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-23",
						0
					],
					"destination": [
						"obj-25",
						0
					],
					"midpoints": [
						449.5,
						330.0,
						425.0,
						330.0,
						425.0,
						345.0,
						29.5,
						345.0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						0
					],
					"destination": [
						"obj-26",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						1
					],
					"destination": [
						"obj-28",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						2
					],
					"destination": [
						"obj-30",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						3
					],
					"destination": [
						"obj-32",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						4
					],
					"destination": [
						"obj-34",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						5
					],
					"destination": [
						"obj-36",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						6
					],
					"destination": [
						"obj-38",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						7
					],
					"destination": [
						"obj-40",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						8
					],
					"destination": [
						"obj-42",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						9
					],
					"destination": [
						"obj-44",
						0
					],
					"hidden": 1
				}
			},
			{
				"patchline": {
					"source": [
						"obj-44",
						0
					],
					"destination": [
						"obj-25",
						0
					],
					"hidden": 1
				}
			}
		]
	}
}
