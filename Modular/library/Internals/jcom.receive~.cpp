/** 
 * \file jcom.receive~.cpp
 * External for Jamoma: Remote audio signal communication
 * By Tim Place, Copyright © 2007
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "Jamoma.h"


/** Object receiving remote audio signals within a module.
 */
typedef struct _audioreceive{	
	t_pxobject		obj;
	void			*dumpout;						///< dumpout outlet

	t_symbol		*attr_target;					///< name of the module we are sending to
	t_object		*obj_target;					///< the hub of the module we are sending to
	t_object		*obj_direct_target;				///< the jcom.in~ object in the module we are sending to
	
	long			num_outputs;					///< spec'd as an argument, 1 to MAX_NUM_CHANNELS
	void			*outlets[MAX_NUM_CHANNELS];
	method			getaudio;						///< the target's "getAudioForChannel" method, see audioreceive_resolve()
} t_audioreceive;


/** The "getAudioForChannel" method of jcom.out~ (A_CANT): sets *vector to the channel's 64-bit output vector
	and *frames to its length, or NULL and 0.
	Max 9 (64-bit) port: double vectors, called directly instead of through object_method(). */
typedef void (*t_getaudio_method)(t_object *x, long channel, double **vector, long *frames);


// Prototypes

/** Object instantiation.
 @param s			Pointer to symbol bassed as message argument to the object.
 @param argc		The number of arguments passed to the object.
 @param argv		Pointer to arguments as an array of atoms.
 @return			Pointer to the newly created object.
 */
void	*audioreceive_new(t_symbol *s, long argc, t_atom *argv);


/** This method is called when the object is free (deleted).
 @param x			Pointer to the object.
 */
void	audioreceive_free(t_audioreceive *x);


/** Method for displaying assist strings for inlets and outlets.
 @param x			Pointer to this object.
 @param b
 @param msg
 @param argc
 @param argv
 */
void	audioreceive_assist(t_audioreceive *x, void *b, long msg, long arg, char *dst);


/** When banged, fill a menu with potential targets.
 @param x			Pointer to this class.
 */
void	audioreceive_bang(t_audioreceive *x);


/** 64-bit audio perform method for the object.
 */
void	audioreceive_perform64(t_audioreceive *x, t_object *dsp64, double **ins, long numins, double **outs, long numouts, long sampleframes, long flags, void *userparam);


/** The 64-bit DSP method for the object, called when compiling the audio chain.
	Max 9 calls only dsp64; the 32-bit dsp method of Jamoma 0.5.7 is gone.
 */
void	audioreceive_dsp64(t_audioreceive *x, t_object *dsp64, short *count, double samplerate, long maxvectorsize, long flags);


/** Look up the hub and the jcom.out~ of the module named by the target attribute.
 */
void	audioreceive_resolve(t_audioreceive *x);


/** Set the name of the module we are part of as an attribute.
 */
t_max_err	audioreceive_attr_settarget(t_audioreceive *x, void *attr, long argc, t_atom *argv);


// Globals
static t_class		*s_audioreceive_class;		///< Required: Global pointer for our class


/************************************************************************************/

void receive_tilde_initclass(void)
{
	long attrflags = 0;
	t_class *c;
	t_object *attr;

	// Define our class
	c = class_new("jcom.receive~", (method)audioreceive_new, (method)audioreceive_free, 
		sizeof(t_audioreceive), (method)NULL, A_GIMME, 0);

	// Make methods accessible for our class:
	class_addmethod(c, (method)audioreceive_bang,		"bang",			0);
	class_addmethod(c, (method)audioreceive_dsp64,		"dsp64", 		A_CANT, 0);
    class_addmethod(c, (method)audioreceive_assist,		"assist", 		A_CANT, 0);
    class_addmethod(c, (method)object_obex_dumpout, 	"dumpout", 		A_CANT,0);  
	
	// ATTRIBUTE: name
	attr = attr_offset_new("target", _sym_symbol, attrflags,
		(method)0, (method)audioreceive_attr_settarget, calcoffset(t_audioreceive, attr_target));
	class_addattr(c, attr);


	// Setup our class to work with MSP
	class_dspinit(c);
	
	// Finalize our class
	class_register(CLASS_BOX, c);
	s_audioreceive_class = c;
}


/************************************************************************************/
// Object Life

// Create
void *audioreceive_new(t_symbol *s, long argc, t_atom *argv)
{
	long			attrstart = attr_args_offset(argc, argv);		// support normal arguments
	t_audioreceive 	*x = (t_audioreceive *)object_alloc(s_audioreceive_class);
	short			i;
	
	if (x) {
		x->dumpout = outlet_new(x, NULL);
		object_obex_store(x, _sym_dumpout, (t_object *)x->dumpout);

		x->attr_target = _sym_nothing;
		x->obj_target = NULL;
		x->obj_direct_target = NULL;
		x->getaudio = NULL;
		x->num_outputs = 2;		// TODO: make this dynamic from args

		for (i=0; i<attrstart; i++) {
			if (argv[i].a_type == A_LONG)
				x->num_outputs = (long)atom_getlong(argv+i);
			else if (argv[i].a_type == A_SYM)
				x->attr_target = atom_getsym(argv+i);
		}
		// the outlets are kept in an array of MAX_NUM_CHANNELS
		if (x->num_outputs < 1 || x->num_outputs > MAX_NUM_CHANNELS) {
			object_warn((t_object*)x, "number of outputs must be 1 to %d, using %d", MAX_NUM_CHANNELS,
						x->num_outputs < 1 ? 1 : MAX_NUM_CHANNELS);
			x->num_outputs = x->num_outputs < 1 ? 1 : MAX_NUM_CHANNELS;
		}
		
		dsp_setup((t_pxobject *)x, 1);
		for (i=0; i < x->num_outputs; i++)
			x->outlets[i] = outlet_new(x, "signal");
		
		x->obj.z_misc = Z_NO_INPLACE;
		attr_args_process(x, argc, argv);					// handle attribute args
	}
	return x;
}


void audioreceive_free(t_audioreceive *x)
{
	dsp_free((t_pxobject *)x);
}


/************************************************************************************/
// Methods bound to input/inlets

// Method for Assistance Messages
void audioreceive_assist(t_audioreceive *x, void *b, long msg, long arg, char *dst)
{
	if (msg==1) 			// Inlets
		strcpy(dst, "input to send to a named module");
	else if (msg==2)		// Outlets
		strcpy(dst, "dumpout");
}


// fill a menu with potential targets
void audioreceive_bang(t_audioreceive *x)
{
	t_atom		a[2];
	t_symbol	**moduleNames = NULL;
	long		numModules = 0;
	long		i;

	jamoma_get_all_module_names(&numModules, &moduleNames);

	atom_setsym(a+0, SymbolGen("clear"));
	outlet_anything(x->dumpout, SymbolGen("menu"), 1, a);
	
	atom_setsym(a+0, SymbolGen("append"));
	for (i=0; i<numModules; i++) {
		atom_setsym(a+1, moduleNames[i]);
		outlet_anything(x->dumpout, SymbolGen("menu"), 2, a);
	}
	if (moduleNames)
		sysmem_freeptr(moduleNames);
}



// Copies the output of the target module's jcom.out~ (after its mix, gain and mute) to the signal outlets.
// Every outlet is written each vector: silence for channels the module does not have. Max orders the two
// objects in its DSP chain: if this one runs first, it gets jcom.out~'s last vector (one vector later).
void audioreceive_perform64(t_audioreceive *x, t_object *dsp64, double **ins, long numins, double **outs, long numouts, long sampleframes, long flags, void *userparam)
{
	t_object			*target = x->obj_direct_target;		// read once: the target attribute may change it
	t_getaudio_method	getaudio = (t_getaudio_method)x->getaudio;
	double				*vector;
	long				frames;
	long				channel;

	for (channel = 0; channel < numouts; channel++) {
		vector = NULL;
		frames = 0;
		if (target && getaudio)
			getaudio(target, channel, &vector, &frames);
		if (!vector || frames < 0)
			frames = 0;
		if (frames > sampleframes)
			frames = sampleframes;
		if (frames)
			memcpy(outs[channel], vector, sizeof(double) * frames);
		if (frames < sampleframes)
			memset(outs[channel] + frames, 0, sizeof(double) * (sampleframes - frames));
	}
}


void audioreceive_dsp64(t_audioreceive *x, t_object *dsp64, short *count, double samplerate, long maxvectorsize, long flags)
{
	audioreceive_resolve(x);	// the module may have been created or freed since the last time

	// Unlike the 32-bit version this always runs, so that unconnected sources still give silence, not old data.
	dsp_add64(dsp64, (t_object*)x, (t_perfroutine64)audioreceive_perform64, 0, NULL);
}


// Find the jcom.out~ of the target module. The method is the same for every jcom.out~, so it is only looked
// up once and never cleared: the perform routine reads the target once and checks it before calling.
void audioreceive_resolve(t_audioreceive *x)
{
	t_object	*hub = NULL;
	t_object	*out = NULL;

	if (x->attr_target && x->attr_target != _sym_nothing)
		hub = jamoma_get_hub_for_module_named(x->attr_target);
	if (hub)
		out = (t_object*)object_method(hub, SymbolGen("getobj_audioout"));	// NULL if the module is not an audio module
	if (out && !x->getaudio)
		x->getaudio = object_getmethod(out, SymbolGen("getAudioForChannel"));
	if (!x->getaudio)
		out = NULL;

	x->obj_target = hub;
	x->obj_direct_target = out;
}


/************************************************************************************/

t_max_err audioreceive_attr_settarget(t_audioreceive *x, void *attr, long argc, t_atom *argv)
{
	x->attr_target = argc ? atom_getsym(argv) : _sym_nothing;
	audioreceive_resolve(x);
	return MAX_ERR_NONE;
}
