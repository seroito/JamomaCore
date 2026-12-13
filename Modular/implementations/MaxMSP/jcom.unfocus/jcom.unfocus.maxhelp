{
	"patcher": {
		"fileversion": 1,
		"rect": [
			100.0,
			100.0,
			620.0,
			420.0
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
						"jcom.unfocus",
						"@description",
						"Take",
						"the",
						"keyboard",
						"focus",
						"away",
						"from",
						"the",
						"box",
						"that",
						"has",
						"it"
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
						540.0,
						36.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "After typing into a number box, the box keeps the keyboard focus: the next keys you press go there too. A bang to jcom.unfocus gives the focus back to the patcher window.",
					"fontname": "Arial",
					"fontsize": 13.0,
					"linecount": 2
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "comment",
					"patching_rect": [
						20.0,
						150.0,
						260.0,
						24.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Release the focus after Enter",
					"fontname": "Arial",
					"fontsize": 16.0
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "flonum",
					"patching_rect": [
						20.0,
						184.0,
						60.0,
						23.0
					],
					"numinlets": 1,
					"numoutlets": 2,
					"fontname": "Arial",
					"fontsize": 13.0,
					"outlettype": [
						"",
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "obj-5",
					"maxclass": "comment",
					"patching_rect": [
						90.0,
						184.0,
						330.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Click here, type a number and press Enter",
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
						217.0,
						30.0,
						23.0
					],
					"numinlets": 1,
					"numoutlets": 1,
					"text": "t b",
					"fontname": "Arial",
					"fontsize": 13.0,
					"outlettype": [
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "newobj",
					"patching_rect": [
						20.0,
						250.0,
						90.0,
						23.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "jcom.unfocus",
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-8",
					"maxclass": "comment",
					"patching_rect": [
						120.0,
						250.0,
						400.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "The number box no longer has the focus: the next keys do not change it",
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-9",
					"maxclass": "comment",
					"patching_rect": [
						20.0,
						296.0,
						260.0,
						24.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "Release the focus at any time",
					"fontname": "Arial",
					"fontsize": 16.0
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "button",
					"patching_rect": [
						20.0,
						330.0,
						23.0,
						23.0
					],
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [
						"bang"
					]
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "comment",
					"patching_rect": [
						53.0,
						330.0,
						300.0,
						21.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "A bang is the only message",
					"fontname": "Arial",
					"fontsize": 13.0
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "newobj",
					"patching_rect": [
						20.0,
						363.0,
						90.0,
						23.0
					],
					"numinlets": 1,
					"numoutlets": 0,
					"text": "jcom.unfocus",
					"fontname": "Arial",
					"fontsize": 13.0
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
						"obj-6",
						0
					],
					"destination": [
						"obj-7",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-10",
						0
					],
					"destination": [
						"obj-12",
						0
					]
				}
			}
		]
	}
}
