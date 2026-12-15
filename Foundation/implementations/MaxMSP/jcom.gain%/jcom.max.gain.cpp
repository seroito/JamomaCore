/* 
 *	External object for Max/MSP/Jitter -- Max Wrapper
 *	Copyright © 2011 by Timothy Place
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "jit.common.h"
#include "max.jit.mop.h"
#include "TTClassWrapperMax.h"


// types and structures
typedef struct _jcom_max_gain {
	t_object	ob;
	void*		obex;
} MaxGainObject;

typedef MaxGainObject* MaxGainObjectPtr;


// method prototypes
t_jit_err	GainClassInit	(void);
TTPtr		MaxGainNew		(t_symbol *s, long argc, t_atom *argv);
void		MaxGainFree		(MaxGainObjectPtr self);


// globals
static t_class* sMaxGainClass = NULL;


/************************************************************************************/

static int jamoma057_main(void);
extern "C" C74_EXPORT void ext_main(void* r) { jamoma057_main(); }	// Jamoma057: the Max 9 entry point
static int jamoma057_main(void)
{
	t_class	*c;
	t_class	*q;
	
	common_symbols_init();		// Jamoma057: TTMatrixReferenceJitterMatrix reads _sym_lock etc.; without this NULL (crash, user test 11)
	TTFoundationInit();
	GainClassInit();	
	// Jamoma057: the Max 6+ Jitter class API (setup, max_jit_classex_* and addmess are gone in Max 9)
	c = class_new("jcom.gain%", (method)MaxGainNew, (method)MaxGainFree, sizeof(MaxGainObject), NULL, A_GIMME, 0);
	max_jit_class_obex_setup(c, calcoffset(MaxGainObject, obex));
	q = (t_class*)jit_class_findbyname(gensym("jcom_gain"));
	max_jit_class_mop_wrap(c, q, 0);								// attrs & methods for name, type, dim, planecount, bang, outputmatrix, etc
	max_jit_class_wrap_standard(c, q, 0);							// attrs & methods for getattributes, dumpout, maxjitclassaddmethods, etc
	class_addmethod(c, (method)max_jit_mop_assist, "assist", A_CANT, 0);	// standard matrix-operator (mop) assist fn
	class_register(CLASS_BOX, c);
	sMaxGainClass = c;
	return 0;
}



/************************************************************************************/
// Object Life Cycle

void *MaxGainNew(t_symbol *s, long argc, t_atom *argv)
{
	MaxGainObjectPtr	self;
	void				*o;
	
	self = (MaxGainObjectPtr)max_jit_object_alloc(sMaxGainClass, gensym("jcom_gain"));
	if (self) {
		o = jit_object_new(gensym("jcom_gain"));
		if (o) {
			max_jit_mop_setup_simple(self, o, argc, argv);			
			max_jit_attr_args(self, argc, argv);
		} 
		else {
			jit_object_error((t_object*)self, (char*)"could not allocate object");
			freeobject((t_object*)self);		// as the SDK's jit.scalebias does: calls the free method
			self = NULL;
		}
	}
	return self;
}


void MaxGainFree(MaxGainObjectPtr self)
{
	max_jit_mop_free(self);
	void* jitob = max_jit_obex_jitob_get(self);
	if (jitob)							// Jamoma057: NULL when jit_object_new failed in the new method
		jit_object_free(jitob);
	max_jit_object_free(self);
}

