{
	"patcher": {
		"fileversion": 1,
		"rect": [
			100.0,
			100.0,
			640.0,
			480.0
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
						"jcom.place",
						"@description",
						"Open",
						"a",
						"window",
						"on",
						"the",
						"display",
						"of",
						"the",
						"window",
						"it",
						"belongs",
						"to"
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
						570.0,
						51.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Max opens a subpatcher window at its saved position, usually on the main display. With two or more displays it can appear far from the patcher you work in. jcom.place moves it to the display of its parent window; a window already there stays where it is.",
					"fontname": "Arial",
					"fontsize": 13.0,
					"linecount": 3
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "comment",
					"patching_rect": [
						20.0,
						166.0,
						300.0,
						24.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "The window of a subpatcher",
					"fontname": "Arial",
					"fontsize": 16.0
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "message",
					"patching_rect": [
						20.0,
						200.0,
						42.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "front",
					"fontname": "Arial",
					"fontsize": 13.0,
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "obj-5",
					"maxclass": "comment",
					"patching_rect": [
						72.0,
						200.0,
						460.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Move this help window to another display, then click",
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-6",
					"maxclass": "newobj",
					"patching_rect": [
						20.0,
						233.0,
						130.0,
						23.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "p example_window",
					"fontname": "Arial",
					"fontsize": 13.0,
					"patcher": {
						"fileversion": 1,
						"rect": [
							100.0,
							100.0,
							400.0,
							200.0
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
									"maxclass": "inlet",
									"patching_rect": [
										150.0,
										14.0,
										30.0,
										30.0
									],
									"numinlets": 0,
									"numoutlets": 1,
									"outlettype": [
										""
									]
								}
							},
							{
								"box": {
									"id": "obj-2",
									"maxclass": "newobj",
									"patching_rect": [
										150.0,
										60.0,
										73.0,
										23.0
									],
									"numinlets": 1,
									"numoutlets": 2,
									"text": "thispatcher",
									"fontname": "Arial",
									"fontsize": 13.0,
									"outlettype": [
										"",
										""
									]
								}
							},
							{
								"box": {
									"id": "obj-3",
									"maxclass": "newobj",
									"patching_rect": [
										30.0,
										60.0,
										72.0,
										23.0
									],
									"numinlets": 1,
									"numoutlets": 0,
									"text": "jcom.place",
									"fontname": "Arial",
									"fontsize": 13.0
								}
							},
							{
								"box": {
									"id": "obj-4",
									"maxclass": "comment",
									"patching_rect": [
										30.0,
										100.0,
										340.0,
										51.0
									],
									"numinlets": 1,
									"numoutlets": 0,
									"text": "jcom.place stands to the left of thispatcher. Max sends from right to left: thispatcher opens the window, then jcom.place moves it to the display of its parent.",
									"fontname": "Arial",
									"fontsize": 13.0,
									"linecount": 3
								}
							}
						],
						"lines": [
							{
								"patchline": {
									"source": [
										"obj-1",
										0
									],
									"destination": [
										"obj-2",
										0
									]
								}
							},
							{
								"patchline": {
									"source": [
										"obj-1",
										0
									],
									"destination": [
										"obj-3",
										0
									]
								}
							}
						]
					}
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "comment",
					"patching_rect": [
						160.0,
						233.0,
						400.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Double-click to see how jcom.place is connected",
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-8",
					"maxclass": "comment",
					"patching_rect": [
						20.0,
						284.0,
						300.0,
						24.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Open a file",
					"fontname": "Arial",
					"fontsize": 16.0
				}
			},
			{
				"box": {
					"id": "obj-9",
					"maxclass": "message",
					"patching_rect": [
						20.0,
						318.0,
						150.0,
						23.0
					],
					"numinlets": 2,
					"numoutlets": 1,
					"text": "load jcom.unfocus.maxhelp",
					"fontname": "Arial",
					"fontsize": 13.0,
					"outlettype": [
						""
					]
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "comment",
					"patching_rect": [
						200.0,
						318.0,
						390.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Opens the file on the display of this window, not larger than it",
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "newobj",
					"patching_rect": [
						20.0,
						351.0,
						72.0,
						23.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "jcom.place",
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "comment",
					"patching_rect": [
						20.0,
						394.0,
						560.0,
						36.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Messages: front, place and bang do the same (move the window this object sits in); load with a file name opens a patcher or help file, as pcontrol does.",
					"fontname": "Arial",
					"fontsize": 13.0,
					"linecount": 2
				}
			}
		],
		"lines": [
			{
				"patchline": {
					"source": [
						"obj-4",
						0
					],
					"destination": [
						"obj-6",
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
						"obj-11",
						0
					]
				}
			}
		]
	}
}
