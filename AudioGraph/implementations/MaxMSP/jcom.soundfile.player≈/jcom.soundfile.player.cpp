/* 
 *	phasor≈
 *	Jamoma AudioGraph external object for Max
 *	Copyright © 2008 by Timothy Place
 * 
 * License: This code is licensed under the terms of the "New BSD License"
 * http://creativecommons.org/licenses/BSD/
 */

#include "maxAudioGraph.h"
#include "ext_path.h"


// Jamoma057: filePath accepts a bare file name (e.g. "jongly.aif") as well as a full path. A name without
// a folder is looked up in Max's search path, like `sfplay~ open jongly.aif`, and replaced by the full path
// on this computer, so patchers and help files need no machine-specific path. A full path is passed on as
// it is; a name Max cannot find is passed on too (libsndfile then reports that it cannot open it).
static t_max_err soundfile_filepath_filter(void* parent, void* attr, long ac, t_atom* av)
{
	if (ac < 1 || atom_gettype(av) != A_SYM)
		return MAX_ERR_NONE;

	const char* name = atom_getsym(av)->s_name;
	if (!name[0] || strchr(name, '/') || strchr(name, '\\') || strchr(name, ':'))
		return MAX_ERR_NONE;				// empty, or already a path

	char		filename[MAX_PATH_CHARS];
	char		fullpath[MAX_PATH_CHARS];
	short		path = 0;
	t_fourcc	type = 0;

	strncpy_zero(filename, name, MAX_PATH_CHARS);
	if (locatefile_extended(filename, &path, &type, NULL, 0))
		return MAX_ERR_NONE;				// not in the search path
	if (path_toabsolutesystempath(path, filename, fullpath))
		return MAX_ERR_NONE;
	atom_setsym(av, gensym(fullpath));
	return MAX_ERR_NONE;
}


static void soundfile_resolve_names(t_class* c)
{
	t_object* attr = (t_object*)class_attr_get(c, gensym("filePath"));
	if (attr)
		attr_addfilterset_proc(attr, (method)soundfile_filepath_filter);
}

static int jamoma057_main(void);
extern "C" C74_EXPORT void ext_main(void* r) { jamoma057_main(); }	// Jamoma057: the Max 9 entry point
static int jamoma057_main(void)
{
	MaxAudioGraphWrappedClassOptionsPtr	options = new MaxAudioGraphWrappedClassOptions;
	TTValue								value(0);
	MaxAudioGraphWrappedClassPtr			c = NULL;

	TTAudioGraphInit();
    
	options->append(TT("generator"), value);
	value = 2L;
	options->append(TT("wrapperDefinesNumOutlets"), value);
	
	wrapAsMaxAudioGraph(TT("soundfile.player"), "jcom.soundfile.player≈", &c, options);
	CLASS_ATTR_STYLE(c->maxClass,		"filePath", 0,	"file");
	soundfile_resolve_names(c->maxClass);
	
	wrapAsMaxAudioGraph(TT("soundfile.player"), "soundfile.player≈", &c, options);
	CLASS_ATTR_STYLE(c->maxClass,		"filePath", 0,	"file");
	soundfile_resolve_names(c->maxClass);
	
	return 0;
}

