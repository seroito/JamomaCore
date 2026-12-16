// Jamoma057: unit tests for Foundation classes that 0.5.7 has but does not test (port-notes/test-plan.md, item 1).
// Ported from the ideas of JamomaCore origin/master (Jamoma 1.0, 2017) Foundation/library/tests/TTDictionary,
// TTList, TTObject and TTRegex .test.cpp; that API differs (TTObject as a handle, named dictionaries), so the
// assertions state what 0.5.7 itself does. Kept in port-tools, not in the library: the shipped libraries stay
// unchanged. Run by unit_tests.cpp ("foundation --ported"), ctest group "ported".
#include "TTFoundationAPI.h"
#include <cstdio>
#include <set>
#include <string>

namespace {

bool keysAre(TTDictionary& d, std::set<std::string> want)
{
	TTValue keys;
	TTSymbol key;
	std::set<std::string> got;
	d.getKeys(keys);
	for (TTUInt32 i = 0; i < keys.getSize(); i++) {
		keys.get(i, key);
		got.insert(key.c_str());
	}
	return got == want;
}

void dictionaryTests(int& errors, int& count)
{
	TTTestLog("TTDictionary (0.5.7 has no names; schema and value are ordinary keys)");
	TTDictionary d;
	TTValue v;
	TTTestAssertion("new dictionary is empty", d.isEmpty() && d.getSize() == 0, count, errors);
	TTTestAssertion("schema of a new dictionary is empty", d.getSchema() == kTTSymEmpty, count, errors);

	d.setSchema(TT("aSchemaName"));
	TTTestAssertion("schema set is returned", d.getSchema() == TT("aSchemaName"), count, errors);

	TTTestAssertion("value of a new dictionary is not found", d.getValue(v) == kTTErrValueNotFound, count, errors);
	d.setValue(1);
	TTInt32 i = 0;
	TTErr err = d.getValue(v);
	v.get(0, i);
	TTTestAssertion("value set is returned", err == kTTErrNone && i == 1, count, errors);

	d.append(TT("gain"), 0.5);
	TTFloat64 f = 0.0;
	err = d.lookup(TT("gain"), v);
	v.get(0, f);
	TTTestAssertion("appended key is found with its value", err == kTTErrNone && f == 0.5, count, errors);
	TTTestAssertion("keys are schema, value, gain (3)",
					keysAre(d, {"schema", "value", "gain"}) && d.getSize() == 3, count, errors);

	d.append(TT("gain"), 0.25);
	d.lookup(TT("gain"), v);
	v.get(0, f);
	TTTestAssertion("append of an existing key replaces its value (still 3 keys)",
					f == 0.25 && d.getSize() == 3, count, errors);

	d.remove(TT("gain"));
	TTTestAssertion("removed key is gone (schema, value)",
					keysAre(d, {"schema", "value"}) && d.lookup(TT("gain"), v) == kTTErrValueNotFound, count, errors);
	TTTestAssertion("removing a missing key is no error", d.remove(TT("nothing")) == kTTErrNone && d.getSize() == 2,
					count, errors);

	TTDictionary copy;
	copy = d;
	d.clear();
	TTTestAssertion("clear empties the dictionary", d.isEmpty() && d.getSize() == 0, count, errors);
	TTTestAssertion("a copy keeps its own keys after the original is cleared",
					keysAre(copy, {"schema", "value"}) && copy.getSchema() == TT("aSchemaName"), count, errors);
}

void listTests(int& errors, int& count)
{
	TTTestLog("TTList");
	TTList l;
	TTTestAssertion("new list is empty", l.getSize() == 0 && l.isEmpty(), count, errors);
	int n = 0;
	for (l.begin(); l.end(); l.next())
		n++;
	TTTestAssertion("iteration over an empty list makes no step", n == 0, count, errors);

	for (int k = 1; k <= 3; k++)
		l.append(TTValue(k));
	TTInt32 sum = 0, order = 0, x = 0;
	for (l.begin(); l.end(); l.next()) {
		l.current().get(0, x);
		sum += x;
		order = order * 10 + x;
	}
	TTTestAssertion("three appended items are iterated in order", l.getSize() == 3 && order == 123 && sum == 6,
					count, errors);

	l.appendUnique(TTValue(2));
	TTTestAssertion("appendUnique does not add an item that is there", l.getSize() == 3, count, errors);
	l.appendUnique(TTValue(4));
	TTTestAssertion("appendUnique adds a new item", l.getSize() == 4, count, errors);

	l.remove(TTValue(1));
	l.getHead().get(0, x);
	TTTestAssertion("remove takes the item out", l.getSize() == 3 && x == 2, count, errors);

	l.clear();
	TTTestAssertion("clear empties the list", l.getSize() == 0 && l.isEmpty(), count, errors);
}

int notified = 0;
void countNotify(TTPtr baton, const TTValue&)
{
	notified += *(int*)baton;
}

void objectTests(int& errors, int& count)
{
	TTTestLog("TTObject (0.5.7: plain pointers, TTObjectReference/TTObjectRelease)");
	TTObjectPtr callback = NULL;
	TTErr err = TTObjectInstantiate(TT("callback"), &callback, kTTValNONE);
	TTTestAssertion("callback is created, valid, referenced once",
					!err && callback && callback->valid && callback->getReferenceCount() == 1, count, errors);
	if (err || !callback)
		return;

	int step = 1;
	callback->setAttributeValue(TT("function"), TTPtr(&countNotify));
	callback->setAttributeValue(TT("baton"), TTPtr(&step));
	TTPtr fn = NULL;
	callback->getAttributeValue(TT("function"), fn);
	TTTestAssertion("pointer attribute set is returned", fn == TTPtr(&countNotify), count, errors);

	notified = 0;
	callback->sendMessage(TT("notify"), kTTValNONE, kTTValNONE);
	TTTestAssertion("notify calls the function with the baton", notified == 1, count, errors);

	TTList l;
	l.append(TTValue(*callback));
	l.iterateObjectsSendingMessage(TT("notify"));
	TTTestAssertion("a list sends a message to the objects in it", notified == 2, count, errors);

	TTObjectPtr second = TTObjectReference(callback);
	TTTestAssertion("TTObjectReference returns the same object, referenced twice",
					second == callback && callback->getReferenceCount() == 2, count, errors);
	TTObjectRelease(&second);
	// 0.5.7 (TTEnvironment::releaseInstance): every release marks the object invalid and sends "objectFreeing"
	// to its observers, also when other references keep it alive; the released pointer is cleared only when the
	// object is deleted. Lists skip invalid objects.
	TTTestAssertion("after one of two releases: still there, referenced once, marked invalid, pointer kept",
					second == callback && callback->getReferenceCount() == 1 && !callback->valid, count, errors);
	l.iterateObjectsSendingMessage(TT("notify"));
	TTTestAssertion("a list skips an object marked invalid", notified == 2, count, errors);
	l.clear();
	// releaseInstance's TT_ASSERT wants a valid object: with TT_DEBUG this second release would crash on purpose
	// (0.5.7 code that releases a shared object twice must make it valid again in between, as here).
	callback->valid = true;
	TTObjectRelease(&callback);
	TTTestAssertion("last release frees the object and clears the pointer", callback == NULL, count, errors);
}

void addressTests(int& errors, int& count)
{
	// Jamoma 1.0's TTRegex test parses with the four global expressions directly. 0.5.7's TTRegex::begin()/end()
	// always return capture group 1, which the attribute and instance expressions (":+", "[.]") do not have, and
	// TTAddressBase::parse relies on where the regex library puts that unmatched group: so the parser is tested
	// through TTAddress, the interface Modular uses. Expected values: what 0.5.7 returns (all as documented).
	TTTestLog("TTAddress parsing (TTRegex)");
	struct Case { const char* address; const char* directory; const char* parent; const char* name;
	              const char* instance; const char* attribute; TTAddressType type; };
	const Case cases[] = {
		{"directory:/parent/name.instance:attribute", "directory", "/parent", "name", "instance", "attribute", kAddressAbsolute},
		{"/parent/name", "", "/parent", "name", "", "", kAddressAbsolute},
		{"/a", "", "/", "a", "", "", kAddressAbsolute},
		{"/", "", "", "/", "", "", kAddressAbsolute},
		{"/a/b.2:value", "", "/a", "b", "2", "value", kAddressAbsolute},
		{"/a/b:attr", "", "/a", "b", "", "attr", kAddressAbsolute},
		{"/a.1/b.2/c.3", "", "/a.1/b.2", "c", "3", "", kAddressAbsolute},
		{"dir:/a", "dir", "/", "a", "", "", kAddressAbsolute},
		{"x", "", "", "x", "", "", kAddressRelative},
		{"a/b", "", "a", "b", "", "", kAddressRelative},
	};
	for (const Case& c : cases) {
		TTAddress a(c.address);
		bool ok = a.getDirectory() == TT(c.directory) && a.getParent() == TTAddress(c.parent) &&
		          a.getName() == TT(c.name) && a.getInstance() == TT(c.instance) &&
		          a.getAttribute() == TT(c.attribute) && a.getType() == c.type;
		if (!ok)
			TTTestLog("%s: directory '%s' parent '%s' name '%s' instance '%s' attribute '%s' type %d", c.address,
					  a.getDirectory().c_str(), a.getParent().c_str(), a.getName().c_str(), a.getInstance().c_str(),
					  a.getAttribute().c_str(), (int)a.getType());
		TTTestAssertion(c.address, ok, count, errors);
	}
}

// Strings in values (2026-12-16): copies shared the string and both freed it; overwritten strings and toString() were never freed.
// Run with AddressSanitizer this also finds the memory errors (ctest of build/local/basan).
void stringValueTests(int& errors, int& count)
{
	TTTestLog("TTValue with strings");
	TTString text("first"), other("second"), got;
	TTValue a(text);
	{
		TTValue b = a, c;
		c = b;
		b = other;
		c.get(0, got);
		TTTestAssertion("a copy has its own string", got == "first", count, errors);
	}
	a.get(0, got);
	TTTestAssertion("the original survives its copies", got == "first", count, errors);
	a.append(1);
	a.append(other);
	a.append(a);			// appends the first value only, as always
	TTTestAssertion("append", a.getSize() == 4 && a.getType(0) == kTypeString && a.getType(1) == kTypeInt32
		&& a.getType(2) == kTypeString && a.getType(3) == kTypeString, count, errors);
	TTValue part;
	part.copyFrom(a, 2);
	part.get(0, got);
	TTTestAssertion("copyFrom", part.getSize() == 2 && got == "second", count, errors);
	a.copyFrom(a, 2);
	a.get(0, got);
	TTTestAssertion("copyFrom itself", a.getSize() == 2 && got == "second", count, errors);
	part.prepend(a);
	part.get(1, got);
	TTTestAssertion("prepend", part.getSize() == 4 && got == "first", count, errors);
	part.set(0, 5);
	part.setSize(1);
	TTTestAssertion("numbers in the place of strings", part.getSize() == 1 && part.getType() == kTypeInt32, count, errors);
	part = text;
	part = 2.5;
	TTTestAssertion("a number assigned over a string", part.getSize() == 1 && part.getType() == kTypeFloat64, count, errors);
	TTValue numbers(TTUInt32(5));
	numbers.append(-7);
	numbers.append(TTInt64(1234567890123456789LL));
	numbers.append(TTFloat64(12345678901.5));
	numbers.append(TT("two words"));
	numbers.toString();
	numbers.get(0, got);
	TTTestAssertion("toString", got == "5 -7 1234567890123456789 12345678901.500000 \"two words\"", count, errors);
	numbers = TTValue(TTFloat64(1e300));
	numbers.toString();
	numbers.get(0, got);
	TTTestAssertion("toString of a number with 301 digits", got.size() == 308, count, errors);
	TTString list("3 word \"two words\"");
	TTValue parsed(list);
	parsed.fromString();
	TTSymbol last;
	parsed.get(2, last);
	TTTestAssertion("fromString", parsed.getSize() == 3 && parsed.getType(0) == kTypeInt32 && last == TT("two words"), count, errors);
	TTString blank("  ");
	parsed = blank;
	parsed.fromString();
	TTTestAssertion("fromString of blanks: no values", parsed.getSize() == 0, count, errors);
}

int finish(const char* name, void (*tests)(int&, int&))
{
	int errors = 0, count = 0;
	TTValue info;
	tests(errors, count);
	TTTestFinish(count, errors, info);
	delete TTDictionaryPtr(TTPtr(info));
	printf("=== ported.%s: %s\n", name, errors ? "FAILED" : "passed");
	return errors ? 1 : 0;
}

}	// namespace

int portedFoundationTests()
{
	return finish("dictionary", dictionaryTests) + finish("list", listTests) + finish("object", objectTests) +
	       finish("address", addressTests) + finish("string values", stringValueTests);
}
