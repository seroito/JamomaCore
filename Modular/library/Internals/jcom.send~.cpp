/** 
 * \file jcom.send~.cpp
 * External for Jamoma: Remote audio signal communication
 * By Tim Place, Copyright © 2007
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "Jamoma.h"

/*
	The way this should work is that we have a jcom.send object with N inlets and one outlet (dumpout)
	When the object receives a 'gettargets' message then it fills a menu via dumpout with all of the targets.
	The target is the OSC name of the target module.
	
	There is then an @target attribute, which is the jcom.in~ that this sends to.  
	
	The number of inlets are defined by an argument.  We need to check at the time that dsp is started to 
	make sure the target actually has the number of audio signals we are sending though...
	
	QUESTION:
	What about Jitter or other 'signals'?  Should they be implemented via a special mode or additions to 
	the plain vanilla jcom.send?
	
	Argument in that case will need to be type-checked: int = number of inputs, symbol = OSCname
*/

typedef struct _audiosend{	
	t_pxobject		obj;
	void			*dumpout;						///< dumpout outlet

	t_symbol		*attr_target;					///< name of the module we are sending to
	t_object		*obj_target;					///< the hub of the module we are sending to
	t_object		*obj_direct_target;				///< the jcom.in~ object in the module we are sending to
	
	long			num_inputs;						///< spec'd as an argument, 1 to MAX_NUM_CHANNELS
	long			num_active;						///< inputs up to the highest connected one (set in dsp64)
	method			remoteaudio;					///< the target's "remoteaudio" method, see audiosend_resolve()
} t_audiosend;


/** The "remoteaudio" method of jcom.in~ (A_CANT): the 64-bit vectors of this object's inputs.
	Max 9 (64-bit) port: double vectors and the vector size, called directly instead of through object_method(). */
typedef void (*t_remoteaudio_method)(t_object *x, double **audioVectors, long numAudioVectors, long sampleframes);


// Prototypes

/** Called at object instantiation.
 @param s			Pointer to symbol bassed as message argument to the object.
 @param argc		The number of arguments passed to the object.
 @param argv		Pointer to arguments as an array of atoms.
 @return			Pointer to the newly created object.
 */
void	*audiosend_new(t_symbol *s, long argc, t_atom *argv);


/** Free up and dispose of the object.
 @param x			Pointer to this object.
 */
void	audiosend_free(t_audiosend *x);


/** Method for displaying assist strings for inlets and outlets.
 @param x			Pointer to this object.
 @param b
 @param msg
 @param argc
 @param argv
 */
void	audiosend_assist(t_audiosend *x, void *b, long msg, long arg, char *dst);


/** When banged, fill a menu with potential targets.
 @param x			Pointer to this class.
 */
void	audiosend_bang(t_audiosend *x);


/** 64-bit audio perform method for the object.
 */
void	audiosend_perform64(t_audiosend *x, t_object *dsp64, double **ins, long numins, double **outs, long numouts, long sampleframes, long flags, void *userparam);


/** The 64-bit DSP method for the object, called when compiling the audio chain.
	Max 9 calls only dsp64; the 32-bit dsp method of Jamoma 0.5.7 is gone.
 */
void	audiosend_dsp64(t_audiosend *x, t_object *dsp64, short *count, double samplerate, long maxvectorsize, long flags);


/** Look up the hub and the jcom.in~ of the module named by the target attribute.
 */
void	audiosend_resolve(t_audiosend *x);


/** Set the hub of the module we are sending to as an attribute.
 @param x			Pointer to this object
 @param attr		Pointer to the attribute
 @param argc
 @param argv
*/
t_max_err	audiosend_attr_settarget(t_audiosend *x, void *attr, long argc, t_atom *argv);


// Globals
static t_class		*s_audiosend_class;					///< Required: Global pointer for our class


/************************************************************************************/

void send_tilde_initclass(void)
{
	long attrflags = 0;
	t_class *c;
	t_object *attr;
	
	// Define our class
	c = class_new("jcom.send~", (method)audiosend_new, (method)audiosend_free, 
		sizeof(t_audiosend), (method)NULL, A_GIMME, 0);

	// Make methods accessible for our class:
	class_addmethod(c, (method)audiosend_bang,			"bang",			0);
	class_addmethod(c, (method)audiosend_dsp64,			"dsp64", 		A_CANT, 0);
    class_addmethod(c, (method)audiosend_assist,		"assist", 		A_CANT, 0);
    class_addmethod(c, (method)object_obex_dumpout, 	"dumpout", 		A_CANT,0);  
	
	// ATTRIBUTE: name
	attr = attr_offset_new("target", _sym_symbol, attrflags,
		(method)0, (method)audiosend_attr_settarget, calcoffset(t_audiosend, attr_target));
	class_addattr(c, attr);

	// Setup our class to work with MSP
	class_dspinit(c);
	
	// Finalize our class
	class_register(CLASS_BOX, c);
	s_audiosend_class = c;
}


/************************************************************************************/
// Object Life

// Create
void *audiosend_new(t_symbol *s, long argc, t_atom *argv)
{
	long			attrstart = attr_args_offset(argc, argv);		// support normal arguments
	t_audiosend 	*x = (t_audiosend *)object_alloc(s_audiosend_class);
	short			i;
	
	if (x) {
		x->dumpout = outlet_new(x, NULL);
		object_obex_store(x, _sym_dumpout, (t_object *)x->dumpout);

		x->attr_target = _sym_nothing;
		x->obj_target = NULL;
		x->obj_direct_target = NULL;
		x->remoteaudio = NULL;
		x->num_active = 0;
		x->num_inputs = 2;		// TODO: make this dynamic from args

		for (i=0; i<attrstart; i++) {
			if (argv[i].a_type == A_LONG)
				x->num_inputs = (long)atom_getlong(argv+i);
			else if (argv[i].a_type == A_SYM)
				x->attr_target = atom_getsym(argv+i);
		}
		// the vectors are kept per channel: never more than MAX_NUM_CHANNELS
		if (x->num_inputs < 1 || x->num_inputs > MAX_NUM_CHANNELS) {
			object_warn((t_object*)x, "number of inputs must be 1 to %d, using %d", MAX_NUM_CHANNELS,
						x->num_inputs < 1 ? 1 : MAX_NUM_CHANNELS);
			x->num_inputs = x->num_inputs < 1 ? 1 : MAX_NUM_CHANNELS;
		}
		
		dsp_setup((t_pxobject *)x, x->num_inputs);
		x->obj.z_misc = Z_NO_INPLACE;
		attr_args_process(x, argc, argv);					// handle attribute args
	}
	return x;
}


void audiosend_free(t_audiosend *x)
{
	dsp_free((t_pxobject *)x);
}


/************************************************************************************/
// Methods bound to input/inlets

// Method for Assistance Messages
void audiosend_assist(t_audiosend *x, void *b, long msg, long arg, char *dst)
{
	if (msg==1) 			// Inlets
		strcpy(dst, "input to send to a named module");
	else if (msg==2)		// Outlets
		strcpy(dst, "dumpout");
}


void audiosend_bang(t_audiosend *x)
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


// Adds the input to the target module's jcom.in~ (see in_remoteaudio): it is mixed into the module's input,
// in the same vector or one vector later, depending on the order Max gives the two objects in its DSP chain.
void audiosend_perform64(t_audiosend *x, t_object *dsp64, double **ins, long numins, double **outs, long numouts, long sampleframes, long flags, void *userparam)
{
	t_object				*target = x->obj_direct_target;		// read once: the target attribute may change it
	t_remoteaudio_method	remoteaudio = (t_remoteaudio_method)x->remoteaudio;

	if (target && remoteaudio && x->num_active)
		remoteaudio(target, ins, x->num_active, sampleframes);
}


void audiosend_dsp64(t_audiosend *x, t_object *dsp64, short *count, double samplerate, long maxvectorsize, long flags)
{
	long	i;

	audiosend_resolve(x);		// the module may have been created or freed since the last time

	x->num_active = 0;
	for (i=0; i < x->num_inputs; i++) {
		if (count[i])
			x->num_active = i+1;
	}
	if (x->num_active)
		dsp_add64(dsp64, (t_object*)x, (t_perfroutine64)audiosend_perform64, 0, NULL);
}


// Find the jcom.in~ of the target module. The method is the same for every jcom.in~, so it is only looked
// up once and never cleared: the perform routine reads the target once and checks it before calling.
void audiosend_resolve(t_audiosend *x)
{
	t_object	*hub = NULL;
	t_object	*in = NULL;

	if (x->attr_target && x->attr_target != _sym_nothing)
		hub = jamoma_get_hub_for_module_named(x->attr_target);
	if (hub)
		in = (t_object*)object_method(hub, SymbolGen("getobj_audioin"));	// NULL if the module is not an audio module
	if (in && !x->remoteaudio)
		x->remoteaudio = object_getmethod(in, SymbolGen("remoteaudio"));
	if (!x->remoteaudio)
		in = NULL;

	x->obj_target = hub;
	x->obj_direct_target = in;
}


/************************************************************************************/

t_max_err audiosend_attr_settarget(t_audiosend *x, void *attr, long argc, t_atom *argv)
{
	x->attr_target = argc ? atom_getsym(argv) : _sym_nothing;
	audiosend_resolve(x);
	return MAX_ERR_NONE;
}
